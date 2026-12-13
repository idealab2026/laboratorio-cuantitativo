import sys
import unittest
import json
import tempfile
import datetime as dt
import os
import signal
import subprocess
import urllib.error
from unittest.mock import patch
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import semantic_worker as worker

class SemanticWorkerTests(unittest.TestCase):
    def test_methodology_is_processed_before_portfolio(self):
        queue={"videos":[
            {"video_id":"P","category":"portfolio_update","methodology_relevance_score":9},
            {"video_id":"M","category":"methodology","methodology_relevance_score":1},
        ]}
        rss={"episodes":[
            {"youtube_video_id":"P","match_status":"matched","audio_url":"https://example/p.mp3"},
            {"youtube_video_id":"M","match_status":"matched","audio_url":"https://example/m.mp3"},
        ]}
        selected=worker.choose_next(queue,rss,set())
        self.assertEqual(selected["queue"]["video_id"],"M")

    def test_new_catalogue_cannot_displace_unfinished_eligible_episode(self):
        queue={"videos":[{"video_id":"NEW","category":"methodology"},
                         {"video_id":"OLD","category":"guest_interview"}]}
        rss={"episodes":[{"youtube_video_id":vid,"match_status":"matched",
                          "audio_url":"https://example.test/a.mp3"} for vid in ("NEW","OLD")]}
        def first(reviewed=(),blocked=()):
            return worker.choose_next(queue,rss,reviewed,blocked,
                                      incomplete={"OLD"})["queue"]["video_id"]
        self.assertEqual(first(),"OLD")
        self.assertEqual(first(blocked={"OLD"}),"NEW")
        self.assertEqual(first(reviewed={"OLD"}),"NEW")

    def test_reviewed_episode_is_skipped(self):
        queue={"videos":[
            {"video_id":"A","category":"methodology","methodology_relevance_score":10},
            {"video_id":"B","category":"methodology","methodology_relevance_score":9},
        ]}
        rss={"episodes":[
            {"youtube_video_id":"A","match_status":"matched","audio_url":"https://example/a.mp3"},
            {"youtube_video_id":"B","match_status":"matched","audio_url":"https://example/b.mp3"},
        ]}
        selected=worker.choose_next(queue,rss,{"A"})
        self.assertEqual(selected["queue"]["video_id"],"B")

    def test_unmatched_audio_is_never_selected(self):
        queue={"videos":[{"video_id":"A","category":"methodology","methodology_relevance_score":10}]}
        rss={"episodes":[{"youtube_video_id":"A","match_status":"unmatched_or_ambiguous","audio_url":"https://example/a.mp3"}]}
        self.assertIsNone(worker.choose_next(queue,rss,set()))

    def test_missing_audio_is_quarantined_not_falsely_reviewed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            queue={"videos":[
                {"video_id":"A","category":"methodology","methodology_relevance_score":10},
                {"video_id":"B","category":"methodology","methodology_relevance_score":9},
            ]}
            rss={"provider":"test","episodes":[
                {"youtube_video_id":"A","match_status":"matched",
                 "audio_url":"https://example.test/a.mp3"},
                {"youtube_video_id":"B","match_status":"matched",
                 "audio_url":"https://example.test/b.mp3"},
            ]}
            (root/"queue.json").write_text(json.dumps(queue))
            (root/"rss.json").write_text(json.dumps(rss))
            error=urllib.error.HTTPError("https://example.test/a.mp3",
                                        404,"Not Found",{},None)
            with (patch.object(worker,"download",side_effect=error),
                  patch.object(worker,"transcribe") as transcribe,
                  patch.object(worker,"load_llm") as llm):
                result=worker.run(root/"queue.json",root/"rss.json",root)
            self.assertEqual(result["status"],"audio_transport_unavailable")
            self.assertEqual(result["http_status"],404)
            self.assertEqual(result["video_id"],"A")
            transcribe.assert_not_called()
            llm.assert_not_called()
            self.assertEqual(list((root/"reviews").glob("*.json")),[])
            self.assertFalse((root/"unavailable_audio.json").read_text().find(
                "https://example.test/a.mp3")>=0)
            blocked=worker.unavailable_ids(root/"unavailable_audio.json")
            self.assertIn("A",blocked)
            selected=worker.choose_next(queue,rss,set(),blocked)
            self.assertEqual(selected["queue"]["video_id"],"B")

    def test_missing_audio_cooldown_expires_and_server_errors_still_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"unavailable_audio.json"
            then=dt.datetime(2026,10,31,12,tzinfo=dt.timezone.utc)
            worker.record_missing_transport(path,"A",410,now=then)
            self.assertEqual(worker.unavailable_ids(path,now=then),{"A"})
            self.assertEqual(worker.unavailable_ids(
                path,now=then+dt.timedelta(hours=49)),set())
            with self.assertRaises(ValueError):
                worker.record_missing_transport(path,"B",503,now=then)

    def test_chunking_preserves_all_lines(self):
        text="\n".join(f"[00:00:{i:02d}] palabra {i}" for i in range(30))
        chunks=worker.chunk_transcript(text,max_chars=100)
        self.assertGreater(len(chunks),1)
        self.assertEqual("\n".join(chunks),text)

    def test_semantic_json_uses_grammar_and_recovers_one_invalid_completion(self):
        class Stub:
            def __init__(self):
                self.kwargs = []
            def create_chat_completion(self, **kwargs):
                self.kwargs.append(kwargs)
                body = '{"evidence": [' if len(self.kwargs) == 1 else '{"evidence":[],"chunk_summary":"Validado"}'
                return {"choices":[{"message":{"content":body}}]}
        llm=Stub()
        result=worker.chat_json(llm,"Extrae solo evidencia","Texto fuente",1600)
        self.assertEqual(result["evidence"],[])
        self.assertEqual(len(llm.kwargs),2)
        self.assertTrue(all(call["response_format"] == {"type":"json_object"} for call in llm.kwargs))
        self.assertEqual(llm.kwargs[1]["temperature"],0)

    def test_semantic_json_rejects_twice_invalid_without_partial_evidence(self):
        class Broken:
            def create_chat_completion(self, **kwargs):
                return {"choices":[{"message":{"content":'{"evidence": ['}}]}
        with self.assertRaisesRegex(ValueError,"llm_invalid_json_after_retry"):
            worker.chat_json(Broken(),"Solo la fuente","Datos",1600)


    def test_sigill_is_classified_without_claiming_a_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(worker.subprocess, "run",
                              return_value=subprocess.CompletedProcess([], -signal.SIGILL)):
                with self.assertRaisesRegex(RuntimeError, "native_asr_sigill"):
                    worker.native_subprocess("asr", {"audio_path": "/tmp/temporary.mp3",
                                                      "model_name": "small"}, tmp)
            self.assertTrue((Path(tmp)/"native_asr_input.json").is_file())
            self.assertFalse((Path(tmp)/"native_asr_output.json").exists())
            self.assertEqual(list(Path(tmp).glob("*.mp3")), [])

    def test_native_child_output_requires_exact_success_and_valid_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            def completed(command, **kwargs):
                output=Path(command[command.index("--stage-output")+1])
                worker.atomic_json(output, {"transcript":"texto " * 110,
                                             "asr":{"word_count":110}})
                self.assertEqual(kwargs["env"]["PYTHONFAULTHANDLER"], "1")
                self.assertEqual(kwargs["env"]["PYTHONUNBUFFERED"], "1")
                self.assertNotIn("shell", kwargs)
                return subprocess.CompletedProcess(command, 0)
            with patch.object(worker.subprocess, "run", side_effect=completed) as invoke:
                output=worker.native_subprocess(
                    "asr",{"audio_path":"/tmp/temporary.mp3","model_name":"small"},tmp)
            self.assertEqual(output["asr"]["word_count"],110)
            self.assertEqual(invoke.call_count,1)
            with self.assertRaisesRegex(ValueError,"reuse previous"):
                worker.native_subprocess(
                    "asr",{"audio_path":"/tmp/temporary.mp3","model_name":"small"},tmp)

    def test_semantic_sigill_keeps_queue_pending_no_false_progress_or_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            queue={"videos":[{"video_id":"SAFE","category":"methodology",
                                "methodology_relevance_score":9}]}
            rss={"provider":"synthetic","episodes":[{
                 "youtube_video_id":"SAFE","match_status":"matched",
                 "audio_url":"https://example.test/episode.mp3",
                 "guid":"synthetic"}]}
            (root/"queue.json").write_text(json.dumps(queue))
            (root/"rss.json").write_text(json.dumps(rss))
            def download_stub(_url,target):
                Path(target).write_bytes(b"temporary" * 256)
                return Path(target).stat().st_size
            calls=[]
            def native_stub(stage, _payload, _directory):
                calls.append(stage)
                if stage == "asr":
                    return {"transcript":"texto "*120,"asr":{"word_count":120}}
                raise RuntimeError("native_analysis_sigill")
            with patch.dict(os.environ,{"BTD_NATIVE_ISOLATION":"1"}), \
                 patch.object(worker,"download",side_effect=download_stub), \
                 patch.object(worker,"native_subprocess",side_effect=native_stub):
                with self.assertRaisesRegex(RuntimeError,"native_analysis_sigill"):
                    worker.run(root/"queue.json",root/"rss.json",root)
            self.assertEqual(calls,["asr","analysis"])
            self.assertFalse((root/"reviews").exists())
            self.assertFalse((root/"semantic_progress.json").exists())
            self.assertFalse(list(root.glob("native_*")))
            self.assertFalse(list(root.glob("*.mp3")))

    def test_cli_child_mode_does_not_process_episode_queue(self):
        with patch.object(worker,"native_stage_child") as child, \
             patch.object(worker,"run") as full:
            worker.main(["--native-stage","asr","--stage-input","/tmp/in",
                         "--stage-output","/tmp/out"])
            child.assert_called_once_with("asr","/tmp/in","/tmp/out")
            full.assert_not_called()

    def test_semantic_job_uses_portable_source_build_after_native_sigill(self):
        # Live Nov-18 SIGILL occurred during Llama(model_path=...) after
        # ASR, model download and llama_cpp import had all succeeded.
        workflow = (ROOT.parent / ".github/workflows/buy_the_dip_semantic.yml").read_text()
        self.assertIn("--no-binary=llama-cpp-python", workflow)
        self.assertIn("--no-cache-dir", workflow)
        self.assertIn("-DGGML_NATIVE=OFF", workflow)
        self.assertIn("-DGGML_AVX2=OFF", workflow)
        self.assertIn("-DGGML_AVX512=OFF", workflow)
        self.assertIn("-DGGML_FMA=OFF", workflow)
        self.assertIn("llama-cpp-python==0.3.31", workflow)
        # Unauthenticated prebuilt CPU wheel could import yet SIGILL on init.
        self.assertNotIn("--extra-index-url", workflow)
        self.assertIn("BTD_NATIVE_ISOLATION: '1'", workflow)

    def test_catalogue_recounts_with_new_mirror_and_keeps_offline_reviews(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for vid in ["A","B"]:
                worker.atomic_json(root/"reviews"/f"{vid}.json",{
                    "status":"machine_first_pass","metadata":{"video_id":vid},
                    "transport":{"youtube_video_id":vid},
                    "analysis":self._summary(),"chunk_evidence":self._chunks()})
            queue={"videos":[{"video_id":v} for v in ("A","B","C")]}
            def recount(ids):
                rss={"episodes":[{"youtube_video_id":v,"match_status":"matched",
                                  "audio_url":"https://example.test/a.mp3"} for v in ids]}
                worker.update_progress(root,queue,rss)
                return worker.read_json(root/"semantic_progress.json")
            before=recount(("A","B"))
            self.assertEqual(before["remaining_official_podcast_count"],0)
            after=recount(("A","C"))
            self.assertEqual(after["reviewed_count"],2)
            self.assertEqual(after["reviewed_official_podcast_count"],1)
            self.assertEqual(after["remaining_official_podcast_count"],1)

    def test_serialized_writers_consume_latest_main_and_catalogue_updates_progress(self):
        directory=ROOT.parent/".github/workflows"
        corpus=(directory/"buy_the_dip_corpus.yml").read_text()
        semantic=(directory/"buy_the_dip_semantic.yml").read_text()
        for workflow in (corpus,semantic):
            self.assertIn("buy-the-dip-research-state",workflow)
            checkout=workflow.split("uses: actions/checkout@v4",1)[1].split("      - ",1)[0]
            self.assertIn("github.ref == 'refs/heads/main' && 'main' || ''",checkout)
        self.assertLess(corpus.index("rss_mirror.py"),corpus.index("update_progress(state,"))
        self.assertLess(corpus.index("update_progress(state,"),corpus.index("git add --"))

    def test_publisher_configures_identity_before_rebase(self):
        workflow = (ROOT.parent / ".github/workflows/buy_the_dip_semantic.yml").read_text()
        publisher = workflow.split("- name: Commit semantic evidence", 1)[1]
        self.assertLess(publisher.index("git config user.name"), publisher.index("\n            git commit -m"))
        self.assertLess(publisher.index("git config user.email"), publisher.index("git pull --rebase"))
        self.assertLess(publisher.index("\n            git commit -m"), publisher.index("git pull --rebase"))
        self.assertIn("git push", publisher)

    def _summary(self):
        return {"episode_summary":"La evidencia es insuficiente para extraer reglas.",
                "process":{"risk":[]}, "candidate_rules":[], "named_examples":[],
                "contradictions_or_uncertainties":[], "automation_readiness":"low"}

    def _chunks(self):
        return [{"chunk":1,"evidence":[],"chunk_summary":"Resumen de prueba"}]

    def test_synthesis_retries_empty_json_and_accepts_no_rules(self):
        from unittest.mock import Mock
        llm=Mock()
        llm.create_chat_completion.side_effect=[
            {"choices":[{"message":{"content":json.dumps(value)}}]}
            for value in ({}, self._summary())]
        result=worker.summarize_episode(llm,{},self._chunks())
        self.assertEqual(result,self._summary())
        self.assertEqual(llm.create_chat_completion.call_count,2)

    def test_required_summary_schema_and_shorter_retry_include_every_chunk(self):
        from unittest.mock import Mock
        llm=Mock()
        chunks=[{"chunk":i,"chunk_summary":f"fragmento-{i}","evidence":[{"stage":"test"}]}
                for i in range(1,8)]
        llm.create_chat_completion.side_effect=[
            {"choices":[{"message":{"content":json.dumps(value)}}]}
            for value in ({},self._summary())]
        worker.summarize_episode(llm,{"video_id":"SAFE"},chunks)
        first,retry=[call.kwargs for call in llm.create_chat_completion.call_args_list]
        self.assertEqual(first["response_format"],retry["response_format"])
        schema=first["response_format"]["schema"]
        self.assertEqual(set(schema["required"]),set(self._summary()))
        self.assertEqual(schema["properties"]["episode_summary"]["minLength"],1)
        self.assertIn("risk",schema["properties"]["process"]["required"])
        self.assertIn("scope",schema["properties"]["candidate_rules"]["items"]["required"])
        self.assertIn('"stage": "test"',first["messages"][1]["content"])
        self.assertNotIn('"stage": "test"',retry["messages"][1]["content"])
        for row in chunks:
            self.assertIn(row["chunk_summary"],retry["messages"][1]["content"])

    def test_incomplete_or_sanitized_away_summary_never_passes(self):
        from unittest.mock import Mock
        llm=Mock()
        for value in ({}, {"episode_summary":"algo"}, {**self._summary(),"episode_summary":"  "},
                      {**self._summary(),"process":{"quote":"literal"}}):
            with self.subTest(value=value):
                llm.create_chat_completion.return_value={
                    "choices":[{"message":{"content":json.dumps(value)}}]}
                with self.assertRaisesRegex(ValueError,"invalid_json_after_retry"):
                    worker.summarize_episode(llm,{},self._chunks())
        self.assertFalse(worker.valid_chunks([]))
        self.assertFalse(worker.valid_chunks([{"chunk":1}]))
        self.assertFalse(worker.valid_chunks(self._chunks()*2))

    def test_resume_only_incomplete_summary_without_new_audio_or_double_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            queue={"videos":[{"video_id":"SAFE","category":"methodology"}]}
            rss={"episodes":[{"youtube_video_id":"SAFE","match_status":"matched",
                              "audio_url":"https://example.test/a.mp3","guid":"g"}]}
            worker.atomic_json(root/"queue",queue)
            worker.atomic_json(root/"rss",rss)
            path=root/"reviews"/"SAFE.json"
            original={"status":"machine_first_pass","metadata":{"video_id":"SAFE"},
                      "reviewed_at_utc":"2026-12-13T12:08:42Z",
                      "transport":{"youtube_video_id":"SAFE","guid":"g"},
                      "models":{"semantic":{"repo":worker.LLM_REPO,"file":worker.LLM_FILE}},
                      "analysis":{},"chunk_evidence":self._chunks()}
            worker.atomic_json(path,original)
            self.assertEqual(worker.reviewed_ids(path.parent),set())
            progress=worker.update_progress(root,queue,rss)
            self.assertEqual(progress["remaining_official_podcast_count"],1)
            def process():
                return worker.run(root/"queue",root/"rss",root)
            with patch.object(worker,"download") as download, patch.object(worker,"native_subprocess") as native:
                for bad in ({"analysis":{},"evidence":self._chunks()},
                            {"analysis":self._summary(),"evidence":[]}):
                    native.return_value=bad
                    with self.assertRaisesRegex(ValueError,"Invalid recovered"):
                        process()
                    self.assertEqual(worker.read_json(path),original)
                    self.assertEqual(worker.read_json(root/"semantic_progress.json"),progress)
                rss["episodes"][0]["guid"]="another"
                worker.atomic_json(root/"rss",rss)
                with self.assertRaisesRegex(ValueError,"Cannot safely resume"):
                    process()
                rss["episodes"][0]["guid"]="g"
                worker.atomic_json(root/"rss",rss)
                native.reset_mock()
                native.return_value={"analysis":self._summary(),"evidence":self._chunks()}
                result=process()
                self.assertEqual(result["status"],"summary_recovered")
                self.assertEqual(result["progress"]["reviewed_count"],1)
                self.assertEqual(result["progress"]["remaining_official_podcast_count"],0)
                recovered=worker.read_json(path)
                self.assertTrue(recovered.pop("analysis_recovered_at_utc"))
                self.assertEqual(recovered,{**original,"analysis":self._summary()})
                self.assertEqual(process()["status"],"nothing_pending_or_waiting_for_transport")
                self.assertEqual(native.call_count,1)
                self.assertEqual(native.call_args.args[:2],("analysis",{
                    "metadata":original["metadata"],"evidence":original["chunk_evidence"]}))
                download.assert_not_called()

    def test_summary_child_uses_only_previously_derived_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            worker.atomic_json(root/"in",{"metadata":{},"evidence":self._chunks()})
            with patch.object(worker,"load_llm") as load, patch.object(worker,"analyze_episode") as full, \
                 patch.object(worker,"summarize_episode",return_value=self._summary()) as summarize:
                worker.native_stage_child("analysis",root/"in",root/"out")
                full.assert_not_called()
                summarize.assert_called_once_with(load.return_value,{},self._chunks())
                self.assertEqual(worker.read_json(root/"out"),
                                 {"analysis":self._summary(),"evidence":self._chunks()})

    def test_new_native_empty_summary_cannot_publish(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            worker.atomic_json(root/"queue",{"videos":[{"video_id":"SAFE"}]})
            worker.atomic_json(root/"rss",{"episodes":[{"youtube_video_id":"SAFE",
                               "match_status":"matched","audio_url":"https://example.test/a.mp3"}]})
            with patch.dict(os.environ,{"BTD_NATIVE_ISOLATION":"1"}), \
                 patch.object(worker,"download",return_value=1234), \
                 patch.object(worker,"native_subprocess",side_effect=[
                    {"transcript":"test","asr":{}},{"analysis":{},"evidence":self._chunks()}]):
                with self.assertRaisesRegex(ValueError,"Incomplete episode review"):
                    worker.run(root/"queue",root/"rss",root)
                self.assertFalse((root/"reviews").exists())
                self.assertFalse((root/"semantic_progress.json").exists())

    def test_sanitizer_removes_verbatim_fields(self):
        value={"summary":"ok","transcript":"secret","nested":{"quote":"literal","rule":"keep"}}
        clean=worker.sanitize(value)
        self.assertNotIn("transcript",clean)
        self.assertNotIn("quote",clean["nested"])
        self.assertEqual(clean["nested"]["rule"],"keep")

if __name__=="__main__":
    unittest.main()
