"""Manually selected listening cues. Never import text, speakers or parameters into signals."""

import hashlib
import json
from datetime import time
from pathlib import Path

# Episode ID, position in the podcast audio, topic to verify. Distinct from a
# canonical rule: machine labels require confirmation against the original audio.
CUES = {
    "solvency": (
        ("NjMXlb6pPDc", "00:27:13"),
        ("GuTe-zWK7Ag", "00:33:15"),
        ("6hmNp6N8Gdo", "00:23:05"),
        ("HBXcRvP29f8", "00:44:08"),
    ),
    "value": (
        ("NjMXlb6pPDc", "00:34:01"),
        ("6hmNp6N8Gdo", "00:16:14"),
        ("O_20WOPPhE4", "00:12:58"),
    ),
    "capital_allocation": (
        ("5SGLgwvrv4U", "00:24:24"),
        ("-EL1QLkTi_A", "00:11:18"),
        ("op5BrwVC36E", "00:41:35"),
        ("ckJ0cRRc7DE", "00:14:04"),
    ),
    "cycle": (
        ("1aXx6NZMf-M", "00:09:28"),
        ("5SGLgwvrv4U", "00:25:00"),
        ("O1I_LIAw36o", "00:09:53"),
    ),
}


def review():
    root = Path(__file__).resolve().parents[1] / "buy_the_dip_state"
    progress = json.loads((root / "semantic_progress.json").read_text())
    rows = []
    for topic, cues in CUES.items():
        for vid, position in cues:
            path = root / "reviews" / (vid + ".json")
            raw = path.read_bytes()
            doc = json.loads(raw)
            m = doc["metadata"]
            t = time.fromisoformat(position)
            seconds = t.hour * 3600 + t.minute * 60 + t.second
            anchors = [
                e
                for group in doc["chunk_evidence"]
                for e in group["evidence"]
                if e.get("timestamp") == position
                and e.get("scope") == "hosts"
                and e.get("paraphrase")
                and "paráfrasis compacta" not in e["paraphrase"]
            ]
            if (
                m["video_id"] != vid
                or m["guest_likely"]
                or m["category"] == "guest_interview"
                or not anchors
                or seconds >= doc["models"]["asr"]["duration_seconds"]
            ):
                raise ValueError(f"Review listening cue {vid} {position}")
            rows.append(
                dict(
                    topic=topic,
                    video=vid,
                    published=m.get("published_date"),
                    audio=m.get("podcast_guid") or m["youtube_url"],
                    position=position,
                    review_sha256=hashlib.sha256(raw).hexdigest(),
                    status=doc["status"],
                )
            )
    return dict(
        catalog=progress["youtube_catalog_count"],
        reviews=progress["reviewed_count"],
        listening_cues=rows,
        verified_audio=False,
        automatic_rules_imported=0,
    )
