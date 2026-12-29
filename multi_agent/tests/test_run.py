"""Offline scientific invariants: no network, no real quotes, no hidden model costs."""
import copy
import unittest
from datetime import date, datetime, timedelta, timezone
from unittest.mock import patch

from multi_agent.run import (advance, blank, validate, committee, freeze_open, settle_open,
                             step, sha, CONFIG_SHA, public_report, benchmark_report, forward_competition_report)
from scripts.operational_clock import clock_plan

FRIDAY = "2026-11-06"
MONDAY = "2026-11-09"
WEEKEND = datetime(2026, 11, 7, 11, tzinfo=timezone.utc)
OPEN = datetime(2026, 11, 9, 14, 30, tzinfo=timezone.utc)


def day(n):
    return (date(2026, 10, 1) + timedelta(days=n)).isoformat()


def bar(open_price, close_price=None, volume=250000):
    close = float(open_price if close_price is None else close_price)
    op = float(open_price)
    return {"date": None, "provider_symbol": None,
            "open": op, "high": max(op, close) * 1.02,
            "low": min(op, close) * .98, "close": close,
            "volume": volume, "dividend": 0.0, "split": 0.0}


def frame(n, session=None, *, a=1.04, b=0.99, market=1.005):
    session = session or day(n)
    bars = {f"F{i:03d}": bar(100) for i in range(460)}
    bars["AAA"] = bar(100 * a ** n, 100 * a ** n)
    bars["BBB"] = bar(100 * b ** n, 100 * b ** n)
    bars["SPY"] = bar(100 * market ** n, 100 * market ** n)
    return {"base": {"session": session}, "effective_sha256": f"{n+1:064x}",
            "last_captured_at_utc": f"{session}T22:45:00Z",
            "view_sha256": "a" * 64, "bars": bars}


class DebateTests(unittest.TestCase):
    def test_empty_state_canonical(self):
        x = blank()
        validate(x)
        self.assertEqual(x["config_sha256"], CONFIG_SHA)
        x["cash"] = 200000
        with self.assertRaises(ValueError):
            validate(x)

    def test_source_and_ideas_are_causal(self):
        days = [(day(i), frame(i)) for i in range(6)]
        d = committee(days)
        self.assertEqual(d["targets"], ["AAA"])
        self.assertEqual(d["debate"][0]["fundamental"], "ABSTAIN_NO_PIT_DATA")
        self.assertEqual(d["debate"][0]["sentiment"], "ABSTAIN_NO_PIT_NEWS")
        # Future bars appended cannot change the already closed 6-session signal.
        self.assertEqual(d, committee(copy.deepcopy(days)))
        self.assertEqual(committee(days[:5])["reason"], "WARMUP")

    def friday_plan(self):
        frames = [(day(i), frame(i)) for i in range(5)]
        snapshot = frame(5, FRIDAY)
        frames.append((FRIDAY, snapshot))
        first = step(blank(), FRIDAY, snapshot, frames, now=WEEKEND, target_session=MONDAY)
        market = {"open": OPEN, "close": OPEN + timedelta(hours=6, minutes=30),
                  "previous": FRIDAY, "session": MONDAY}
        preopen = OPEN - timedelta(minutes=5)
        lane = freeze_open(first, snapshot, market, preopen)
        lock = clock_plan(preopen, market, {}, "a" * 40, debate_lane=lane)
        return first, market, lane, lock

    def test_retired_target_does_not_reallocate_or_block_other_names(self):
        from unittest.mock import patch
        book, market, _, _ = self.friday_plan()
        book["pending"]["targets"]=["AAA","HALT"]
        book["decisions"][-1]["targets"]=["AAA","HALT"]
        book["state_sha256"]=sha(book)
        prep=OPEN-timedelta(minutes=5)
        now=OPEN+timedelta(minutes=2)
        quote={"price":125.,"quote_at_utc":OPEN.isoformat(),"observed_at_utc":now.isoformat()}
        with patch("market_data.revisions.unavailable_symbols",return_value={"HALT"}):
            lane=freeze_open(book,frame(5,FRIDAY),market,prep)
            self.assertEqual(lane["required_tickers"],["AAA"])
            lock=clock_plan(prep,market,{},"a"*40,debate_lane=lane)
            after,status=settle_open(book,book,lane,lock,now,market,{"AAA":quote,"HALT":quote})
            self.assertEqual(status,"settled_native_paper")
            self.assertEqual(set(after["holdings"]),{"AAA"})
            self.assertEqual(after["events"][-1]["suspended_symbols"],["HALT"])
            self.assertEqual(book["pending"]["targets"],["AAA","HALT"])

    def test_observed_next_open_is_idempotent_and_closes_without_duplicate(self):
        first, market, lane, lock = self.friday_plan()
        self.assertEqual(len(first["decisions"][-1]["source_views"]), 6)
        self.assertEqual(first["decisions"][-1]["source_views"][-1]["effective_sha256"], first["decisions"][-1]["source_sha256"])
        self.assertEqual(first["cash"], 100000)
        self.assertFalse(first["holdings"])
        self.assertEqual(first["pending"]["targets"], ["AAA"])
        now = OPEN + timedelta(minutes=2)
        quote = {"price": 125., "quote_at_utc": OPEN.isoformat(), "observed_at_utc": now.isoformat()}
        quotes = {"AAA": quote}
        second, status = settle_open(first, first, lane, lock, now, market, quotes)
        self.assertEqual(status, "settled_native_paper")
        self.assertEqual(second["pending"], None)
        self.assertGreater(second["holdings"]["AAA"], 0)
        public = public_report(second)
        self.assertTrue(public["post_close_opening"])
        self.assertEqual(public["last_session"], FRIDAY)
        self.assertEqual(public["positions"], 0)
        self.assertEqual(public["fills"], 1)
        opening, = public["openings"]
        self.assertEqual(opening["lock_sha256"], lock["lock_sha256"])
        self.assertEqual(opening["actions"][0]["quantity"], second["holdings"]["AAA"])
        self.assertEqual(opening["actions"][0]["side"], "buy")
        self.assertNotIn("targets", opening)
        self.assertNotIn("prior_close_holdings", opening)
        corrupted = copy.deepcopy(second)
        corrupted["cash"] += 10
        corrupted["state_sha256"] = sha(corrupted)
        with self.assertRaisesRegex(ValueError, "does not reconcile"):
            public_report(corrupted)
        buy = next(e for e in second["events"] if e["event"] == "BUY")
        self.assertEqual(buy["signal_session"], FRIDAY)
        self.assertAlmostEqual(buy["price"], 125 * 1.0005)
        self.assertEqual(settle_open(second, first, lane, lock, now, market, quotes),
                         (second, "already_settled"))
        snapshot = frame(6, MONDAY)
        snapshot["bars"]["AAA"]["dividend"] = 1.0
        closed = step(second, MONDAY, snapshot, now=market["close"] + timedelta(hours=2))
        self.assertEqual(closed["events"], second["events"])
        self.assertAlmostEqual(closed["cash"], second["cash"])
        self.assertEqual(closed["last_session"], MONDAY)

    def test_missing_and_late_quote_never_fill(self):
        book, market, lane, lock = self.friday_plan()
        self.assertEqual(settle_open(book, book, lane, lock, OPEN, market, {}),
                         (book, "awaiting_fresh_quotes"))
        late = OPEN + timedelta(minutes=31)
        self.assertEqual(settle_open(book, book, lane, lock, late, market, {}),
                         (book, "opening_window_missed"))
        closed = step(book, MONDAY, frame(6, MONDAY), now=market["close"] + timedelta(hours=2))
        self.assertEqual([x["event"] for x in closed["events"]], ["OPEN_CANCELLED"])
        self.assertEqual(closed["cash"], 100000)

    def test_gap_marks_verified_sessions_only_and_does_not_invent_decisions(self):
        old = step(blank(), "2026-11-02", frame(0, "2026-11-02"), now=WEEKEND)
        dates = ["2026-10-30", "2026-11-02", "2026-11-03",
                 "2026-11-04", "2026-11-05", FRIDAY]
        source = {day: frame(i, day) for i, day in enumerate(dates)}
        with patch("multi_agent.run.load_effective", side_effect=lambda root, day: source[day]):
            recovered = advance(old, (FRIDAY, "2026-11-05", MONDAY, True), WEEKEND)
        self.assertEqual(recovered["history"][:1], old["history"])
        self.assertEqual([row["session"] for row in recovered["history"]], dates[1:])
        self.assertTrue(all(row["recovered_close_only"] for row in recovered["history"][1:-1]))
        self.assertFalse(recovered["events"])
        self.assertEqual([decision["session"] for decision in recovered["decisions"]], [FRIDAY])
        self.assertEqual(recovered["pending"]["issued_at_utc"], WEEKEND.isoformat())

    def test_no_fill_if_wrong_session_or_weak_coverage(self):
        x = frame(5, "2026-11-06")
        with self.assertRaises(ValueError):
            step(blank(), MONDAY, x, now=WEEKEND, target_session="2026-11-10")
        x["base"]["session"] = "2026-11-09"
        x["bars"] = {"SPY": bar(100)}
        with self.assertRaisesRegex(ValueError, "coverage"):
            step(blank(), MONDAY, x, now=WEEKEND, target_session="2026-11-10")

    def test_decision_rejects_late_or_inconsistent_source_views(self):
        frames = [(day(i), frame(i)) for i in range(5)]
        snapshot = frame(5, FRIDAY)
        frames.append((FRIDAY, snapshot))
        late = copy.deepcopy(frames)
        late[0][1]["last_captured_at_utc"] = "2026-11-08T15:00:00+00:00"
        with self.assertRaisesRegex(ValueError, "not available"):
            step(blank(), FRIDAY, snapshot, late, now=WEEKEND, target_session=MONDAY)
        changed = copy.deepcopy(frames)
        changed[-1][1]["view_sha256"] = "b" * 64
        with self.assertRaisesRegex(ValueError, "differs from current"):
            step(blank(), FRIDAY, snapshot, changed, now=WEEKEND, target_session=MONDAY)

    def test_portfolio_risk_abstains_when_market_down(self):
        frames = [(day(i), frame(i, market=.96)) for i in range(6)]
        self.assertEqual(committee(frames)["targets"], [])
        snapshot = frames[-1][1]
        snapshot["base"]["session"] = FRIDAY
        frames[-1] = (FRIDAY, snapshot)
        flat = step(blank(), FRIDAY, snapshot, frames, now=WEEKEND, target_session=MONDAY)
        self.assertEqual(flat["decisions"][-1]["targets"], [])
        self.assertIsNone(flat["pending"])
        closed = step(flat, MONDAY, frame(6, MONDAY), now=OPEN + timedelta(hours=9))
        self.assertEqual(closed["events"], [])

    def test_frozen_state_checksum(self):
        x = blank()
        x["state_sha256"] = sha(x)
        validate(x)
        x["events"].append({"fake": "retroactive"})
        with self.assertRaisesRegex(ValueError, "history"):
            validate(x)


if __name__ == "__main__":
    unittest.main()


class PublicReportTests(unittest.TestCase):
    def test_existing_book_projection_is_bounded_and_discloses_recovered_marks(self):
        import json
        from pathlib import Path
        path = Path(__file__).resolve().parents[2] / "multi_agent_state/ledger.json"
        if not path.exists():
            self.skipTest("No production paper ledger in this checkout")
        doc = json.loads(path.read_text())
        output = public_report(doc)
        self.assertEqual(output["ledger_sha256"], doc["state_sha256"])
        self.assertEqual(len(output["history"]), len(doc["history"]))
        self.assertEqual(output["fills"], sum(e.get("event") in ("BUY", "SELL") for e in doc["events"]))
        self.assertNotIn("holdings", output)
        self.assertNotIn("decisions", output)

    def test_broken_lineage_or_last_mark_is_rejected_even_with_recomputed_hash(self):
        book = step(blank(), "2026-11-06", frame(0, "2026-11-06"), now=WEEKEND)
        for mutate in (lambda s: s["source_chain"][0].update(session="2026-11-05"),
                       lambda s: s["history"][0].update(cash=1),
                       lambda s: s["events"].append({"event": "BUY"})):
            broken = copy.deepcopy(book)
            mutate(broken)
            broken["state_sha256"] = sha(broken)
            with self.assertRaises(ValueError):
                public_report(broken)

    def test_unstarted_book_does_not_invent_performance(self):
        self.assertEqual(public_report(blank())["status"], "unavailable")


class BenchmarkTests(unittest.TestCase):
    def test_verified_additions_to_other_symbols_preserve_only_the_original_spy(self):
        import tempfile
        from pathlib import Path
        from market_data.revisions import append_missing, load_effective
        from market_data.snapshot import make_snapshot, write_immutable

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            names = [f"F{i:03d}" for i in range(503)]
            row = {**bar(100), "date": FRIDAY}
            stamp = FRIDAY + "T22:45:00Z"
            write_immutable(root, make_snapshot(FRIDAY, names, {"SPY": row}, captured_at_utc=stamp))
            base = step(blank(), FRIDAY, load_effective(root, FRIDAY), now=WEEKEND)
            expected = benchmark_report(base, root)
            append_missing(root, FRIDAY, {names[0]: row}, captured_at_utc=stamp)
            recorded = step(blank(), FRIDAY, load_effective(root, FRIDAY), now=WEEKEND)
            before = copy.deepcopy(recorded)
            append_missing(root, FRIDAY, {names[1]: row}, captured_at_utc=stamp)
            self.assertEqual(benchmark_report(base, root), expected)
            self.assertEqual(benchmark_report(recorded, root), expected)
            self.assertEqual(recorded, before)

            for change in (
                lambda d: d["bars"]["SPY"].update(dividend=1),
                lambda d: d["base"]["bars"].pop("SPY"),
                lambda d: d["revision_hashes"].pop(0),
                lambda d: d.update(effective_sha256="f"*64),
                lambda d: d["base"].update(session=MONDAY),
            ):
                source = load_effective(root, FRIDAY)
                change(source)
                with self.assertRaisesRegex(ValueError, "differs"):
                    benchmark_report(recorded, loader=lambda root, session: source)

    def test_exact_sessions_include_cash_dividend_without_inventing_fills(self):
        start = step(blank(), "2026-11-06", frame(0, "2026-11-06"), now=WEEKEND)
        book = step(start, "2026-11-09", frame(1, "2026-11-09"), now=WEEKEND)
        sources = {"2026-11-06": frame(0, "2026-11-06"),
                   "2026-11-09": frame(1, "2026-11-09")}
        sources["2026-11-06"]["bars"]["SPY"]["close"] = 100
        sources["2026-11-09"]["bars"]["SPY"]["close"] = 110
        sources["2026-11-09"]["bars"]["SPY"]["dividend"] = 2
        result = benchmark_report(book, loader=lambda root, day: sources[day])
        self.assertEqual([x["date"] for x in result["history"]], ["2026-11-06", "2026-11-09"])
        self.assertAlmostEqual(result["history"][-1]["nav"], 112000)
        self.assertEqual(result["method"], "first_close_hold_dividends_cash_no_costs")
        changed = copy.deepcopy(sources)
        changed["2026-11-09"]["effective_sha256"] = "f" * 64
        with self.assertRaisesRegex(ValueError, "differs"):
            benchmark_report(book, loader=lambda root, day: changed[day])
        changed = copy.deepcopy(sources)
        changed["2026-11-09"]["bars"]["SPY"]["split"] = 2
        with self.assertRaisesRegex(ValueError, "corporate actions"):
            benchmark_report(book, loader=lambda root, day: changed[day])


class ProspectiveCashParticipationTests(unittest.TestCase):
    def setUp(self):
        frames=[(day(i),frame(i,market=.96)) for i in range(5)]
        self.source=frame(5,FRIDAY,market=.96)
        frames.append((FRIDAY,self.source))
        self.book=step(blank(),FRIDAY,self.source,frames,now=WEEKEND,target_session=MONDAY)
        self.loader=lambda root,day:self.source
        self.close_time=OPEN+timedelta(hours=9)

    def test_waits_until_a_genuine_close_then_enters_at_cash_nav(self):
        waiting=forward_competition_report(self.book,loader=self.loader)
        self.assertEqual(waiting['status'],'awaiting_first_close')
        self.assertIsNone(waiting['return_pct'])
        self.assertEqual(waiting['target_session'],MONDAY)
        self.assertEqual(waiting['history'],[])
        marked=step(self.book,MONDAY,frame(6,MONDAY),now=self.close_time)
        out=forward_competition_report(marked,loader=self.loader)
        self.assertEqual(out['status'],'paper_active')
        self.assertEqual(out['first_session'],MONDAY)
        self.assertEqual(out['return_pct'],0)
        self.assertEqual(len(out['history']),1)
        self.assertEqual(marked['events'],[])
        self.assertFalse(out['comparison_eligible'])
        self.assertFalse(out['scientific_validation'])

    def test_recovered_or_early_close_cannot_start_competition(self):
        recovered=step(self.book,MONDAY,frame(6,MONDAY),now=self.close_time,recovery=True)
        self.assertEqual(forward_competition_report(recovered,loader=self.loader)['status'],'awaiting_first_close')
        early=step(self.book,MONDAY,frame(6,MONDAY),now=OPEN+timedelta(hours=1))
        self.assertEqual(forward_competition_report(early,loader=self.loader)['status'],'awaiting_first_close')
        bad=copy.deepcopy(self.source);bad['last_captured_at_utc']='2026-11-08T12:00:00+00:00'
        self.assertIsNone(forward_competition_report(self.book,loader=lambda root,day:bad))
        future=step(self.book,MONDAY,frame(6,MONDAY),now=self.close_time)
        prior=OPEN-timedelta(minutes=1)
        self.assertEqual(forward_competition_report(future,loader=self.loader,now=prior)['status'],'awaiting_first_close')

    def test_no_fake_cash_admission_after_an_unrecorded_change(self):
        marked=step(self.book,MONDAY,frame(6,MONDAY),now=self.close_time)
        marked['history'][-1]['nav']=100001
        marked['state_sha256']=sha(marked)
        out=forward_competition_report(marked,loader=self.loader)
        self.assertEqual(out['status'],'awaiting_first_close')
        self.assertIsNone(out['return_pct'])
