import unittest
import copy
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from operational_clock import clock_plan

from build_opening_plan import explain_inactive_plan, plan_track


class OpeningPlanTest(unittest.TestCase):
    def test_only_a_documented_weekly_abstention_explains_an_idle_ahp_book(self):
        day, previous, target = "2026-12-11", "2026-12-14", "2026-12-15"
        signal = {"status": "insufficient_technical_candidates", "asof": day, "selections": []}
        book = {"last_signal_session": day, "pending_signal": signal, "forward_book": None,
                "equity": [{"date": day, "decision_recorded": True}]}
        def display(state, week_close=day):
            track = plan_track("IL-037", state, target, previous)
            explain_inactive_plan("IL-037", state, track, target, previous, week_close)
            return track
        shown = display(book)
        self.assertEqual(shown.pop("inactivity"), "weekly_no_selection")
        self.assertEqual(shown, plan_track("IL-037", book, target, previous))
        self.assertEqual(shown["status"], "stale")
        self.assertNotIn("inactivity", display(book, "2026-12-04"))
        for changes in ({"equity": []}, {"positions": {"ABC": {}}},
                        {"pending_signal": dict(signal, status="no_data")},
                        {"pending_signal": dict(signal, selections=[{"ticker": "ABC"}])}):
            self.assertNotIn("inactivity", display(dict(book, **changes)))

    def test_display_recovery_requires_a_dated_policy_and_no_orders(self):
        previous, target, first = "2026-12-14", "2026-12-15", "2026-12-16"
        book = {"last_session": previous, "positions": {"DE": {}},
                "pending": {"buys": {}, "sells": []}, "outage_control": {
                    "first_trading_session": first,
                    "policy": "retain_holdings_no_outage_fills_resume_at_future_open"}}
        def display(state):
            track = plan_track("IL-044", state, target, previous)
            explain_inactive_plan("IL-044", state, track, target, previous, "2026-12-11")
            return track
        shown = display(book)
        self.assertEqual(shown.pop("inactive_until"), first)
        self.assertEqual(shown, plan_track("IL-044", book, target, previous))
        self.assertNotIn("inactive_until", display(dict(book, last_session="2026-12-11")))
        self.assertNotIn("inactive_until", display(dict(book, pending={"buys": {}, "sells": ["DE"]})))

    def test_genetic_recovered_mark_does_not_override_inactive_session(self):
        previous, target = "2026-12-14", "2026-12-15"
        book = {"last_session": previous, "positions": {"DE": {}},
                "pending": {"buys": {}, "sells": ["DE"]}}
        for control in (None, {}, {"first_trading_session": "2026-12-16"},
                        {"first_trading_session": "2026-02-31"}):
            plan = plan_track("IL-044", dict(book, outage_control=control), target, previous)
            self.assertEqual((plan["status"], plan["holdings"], plan["orders"]), ("paused", ["DE"], []))
        for state in (book, dict(book, outage_control={"first_trading_session": target})):
            plan = plan_track("IL-044", state, target, previous)
            self.assertEqual((plan["status"], plan["orders"][0]["ticker"]), ("recorded", "DE"))

    def test_weekly_unobserved_exit_is_recovery_only_on_a_later_session(self):
        book = {"equity": [{"date": "2026-12-04"}],
                "positions": {"AAPL": {}}, "pending": [],
                "paused_missing_quotes": {"reason": "unobserved_weekly_exit",
                    "date": "2026-12-04", "missed_exit_sessions": ["2026-12-04"]}}
        plan = plan_track("IL-024", book, "2026-12-07", "2026-12-04")
        self.assertEqual(plan["status"], "paused")
        self.assertEqual(plan["orders"], [])
        self.assertEqual(plan["holdings"], ["AAPL"])
        self.assertTrue(plan["recovery_exit_due"])
        book["paused_missing_quotes"]["reason"] = "missing_prices"
        self.assertNotIn("recovery_exit_due", plan_track("IL-024", book, "2026-12-07", "2026-12-04"))

    def test_equal_weight_plan_does_not_advertise_unsettled_cash_mergers_as_ready(self):
        previous, target = "2026-12-04", "2026-12-07"
        book = {"equity": [{"date": previous, "nav": 100000.}],
                "positions": {"OTHER": {}}, "pending": {}, "cash": 100.,
                "receivables": {"AES_CASH_2026-12-02": {"status": "unsettled"}},
                "outage_control": {"first_trading_session": target}}
        plan = plan_track("IL-010", book, target, previous)
        self.assertEqual(plan["status"], "paused")
        self.assertEqual(plan["orders"], [])
        self.assertEqual(plan["holdings"], ["OTHER"])

    def test_equal_weight_plan_accepts_only_reconciled_nonspendable_cash_rights(self):
        from classic_sp500.cash_merger_recovery import AES_STUB, BOOK, EFFECTIVE, LAST_VERIFIED, convert
        previous, target = "2026-12-04", "2026-12-07"
        book = {
            "equity": [{"date": LAST_VERIFIED, "nav": 100000.}],
            "positions": {ticker: {"shares": 3.75, "cost": 100., "stop": None, "target": None}
                          for ticker in ("AES", "TECH", "OTHER")},
            "cash": 10., "pending": {}, "events": [],
            "outage_control": {"first_trading_session": target},
        }
        convert(BOOK, book, EFFECTIVE, recorded_at="2026-12-04T22:00:00+00:00")
        book["equity"].append({"date": previous, "nav": 99999.})
        original = copy.deepcopy(book)
        plan = plan_track("IL-010", book, target, previous)
        self.assertEqual((plan["status"], plan["orders"], plan["holdings"]), ("recorded", [], ["OTHER"]))
        self.assertEqual(book, original)
        book["receivables"][AES_STUB]["fixed_cash"] = "99999.00"
        self.assertEqual(plan_track("IL-010", book, target, previous)["status"], "paused")
        book = original
        book["pending"]["TECH"] = {"side": "buy", "signal_date": previous}
        self.assertEqual(plan_track("IL-010", book, target, previous)["status"], "paused")

    def test_only_orders_for_target_are_admitted_and_missing_days_stay_stale(self):
        previous, target = "2026-11-05", "2026-11-06"
        book = {
            "equity": [{"date": "2026-11-04"}],
            "positions": {"SPY": {}},
            "pending": [
                {"ticker": "AAPL", "signal_date": previous},
                {"ticker": "MSFT", "signal_date": "2026-11-04"},
                {"ticker": "NVDA", "signal_date": previous, "expected_fill_session": "2026-11-09"},
                {"ticker": "TSLA", "signal_date": target, "expected_fill_session": target},
            ],
        }
        daily = plan_track("IL-042", book, target, previous)
        self.assertEqual(daily["status"], "stale")
        self.assertEqual(daily["holdings"], ["SPY"])
        self.assertEqual([(o["ticker"], o["target_session"]) for o in daily["orders"]], [("AAPL", target)])
        self.assertEqual(daily["undated"], 1)

        monthly = plan_track("IL-039", book, target, previous)
        self.assertEqual(monthly["orders"], [])
        self.assertEqual(monthly["undated"], 2)

        archived = plan_track("IL-032", book, target, previous)
        self.assertEqual(archived["status"], "archived")
        self.assertEqual(archived["orders"], [])

    def test_audit_script_entrypoint_resolves_classic_root_claim_contract(self):
        # Running from scripts/ must import the identical shared verifier as
        # the forward executor, without depending on PYTHONPATH or test order.
        import subprocess
        import sys
        root = Path(__file__).resolve().parents[1]
        code = (
            "import sys; sys.path.insert(0,'scripts'); "
            "from build_opening_plan import plan_track; "
            "p=plan_track('IL-012',"
            "{'equity':[{'date':'2026-11-18'}],"
            "'receivables':{'UNKNOWN':{'status':'unsettled'}},"
            "'positions':{},'pending':{}},"
            "'2026-11-19','2026-11-18'); "
            "assert p['status']=='paused',p"
        )
        executed = subprocess.run(
            [sys.executable, "-I", "-c", code], cwd=root,
            capture_output=True, text=True, timeout=20)
        self.assertEqual(executed.returncode, 0, executed.stderr)

    def test_il012_19nov_preopen_ready_only_if_18nov_close_and_claim_are_valid(self):
        # Deterministic historical fixture, not the mutable production ledger.
        # This test must still pass AFTER the real 18-Nov close is written.
        from classic_sp500.corporate_actions import ACTION, EFFECTIVE, ISSUER, REFERENCE
        previous, target = "2026-11-18", "2026-11-19"
        observed = "2026-11-03T16:28:14+00:00"
        book = {
            "equity": [{"date": "2026-11-17", "nav": 107741.70}],
            "positions": {ticker: {} for ticker in (
                "ABT", "DRI", "IDXX", "KMB", "LH", "MNST", "SJM", "WELL")},
            "pending": {},
            "cash": 5000.,
            "outage_control": {"first_trading_session": target},
            "receivables": {ACTION: {
                "action_id": ACTION, "effective_session": EFFECTIVE,
                "status": "unsettled", "symbol": "KMB",
                "source_url": ISSUER, "valuation_reference_url": REFERENCE,
                "valuation_policy": "occ_temporary_reference_applied_to_paper_claim",
                "recorded_at_utc": observed, "fixed_cash": "2257.90",
                "fractional_shares": "0.34802970125",
                "allocated_cost": 2169.9297082280136,
            }},
            "events": [{
                "type": "corporate_merger_entitlement",
                "action_id": ACTION, "date": EFFECTIVE,
                "source_url": ISSUER, "valuation_reference_url": REFERENCE,
                "cash_credited": 0, "trades_executed": 0,
                "recorded_at_utc": observed,
                "original_position": {"shares": 645.114733, "cost": 11874.999992119001},
                "successor_whole_shares": 94,
                "fractional_shares": "0.34802970125",
                "fixed_cash_receivable": "2257.90",
            }],
        }
        self.assertEqual(
            plan_track("IL-012", book, target, previous)["status"], "stale")
        book["equity"].append({"date": previous, "nav": 107741.70,
                               "provisional_corporate_valuation": True})
        eligible = plan_track("IL-012", book, target, previous)
        self.assertEqual(eligible["status"], "recorded")
        self.assertEqual(eligible["session"], previous)
        self.assertEqual(eligible["orders"], [])
        self.assertEqual(eligible["holdings"], sorted(book["positions"]))
        market_open = datetime(2026, 11, 19, 14, 30, tzinfo=timezone.utc)
        market = {"session": target, "previous": previous,
                  "open": market_open, "close": market_open + timedelta(hours=6, minutes=30)}
        lane = clock_plan(market_open-timedelta(minutes=10),
                          market, {"IL-012": eligible}, "a"*40)["slots"]["IL-012"]
        self.assertTrue(lane["execution_ready"])
        self.assertEqual(lane["monitor_tickers"], sorted(book["positions"]))
        self.assertEqual(lane["orders"], [])
        self.assertFalse(lane["exit_only_ready"])

        for field, invalid in (("status", "unreviewed"),
                               ("fixed_cash", "999999"),
                               ("action_id", "forged")):
            wrong = copy.deepcopy(book)
            wrong["receivables"][ACTION][field] = invalid
            plan = plan_track("IL-012", wrong, target, previous)
            self.assertEqual((plan["status"], plan["orders"]), ("paused", []), field)
            rejected = clock_plan(market_open-timedelta(minutes=10),
                                  market, {"IL-012": plan}, "a"*40)
            self.assertFalse(rejected["slots"]["IL-012"]["execution_ready"])
            self.assertEqual(rejected["slots"]["IL-012"]["monitor_tickers"], [])
        wrong = copy.deepcopy(book)
        wrong["receivables"]["UNKNOWN"] = {"status": "unsettled"}
        self.assertEqual(plan_track("IL-012", wrong, target, previous)["status"], "paused")
        wrong = copy.deepcopy(book)
        wrong["outage_control"]["first_trading_session"] = "2026-11-20"
        self.assertEqual(plan_track("IL-012", wrong, target, previous)["status"], "paused")
        wrong = copy.deepcopy(book)
        wrong["paused_missing_quotes"] = {"missing_tickers": ["KMB"]}
        self.assertEqual(plan_track("IL-012", wrong, target, previous)["status"], "paused")
        self.assertEqual(book["receivables"][ACTION]["status"], "unsettled")
