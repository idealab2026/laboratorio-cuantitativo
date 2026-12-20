"""Cross-engine tests with an isolated cash-only corporate action."""
import copy
import json
import unittest
from pathlib import Path
from datetime import datetime, timezone
from unittest.mock import patch

from market_data import cash_rights

ROOT = Path(__file__).resolve().parents[2]
LAST, DAY, NEXT = "2026-12-21", "2026-12-22", "2026-12-23"
ROW = {"source":"https://www.sec.gov/Archives/test-only",
       "reason":"acquired", "effective":DAY, "exclude_from":DAY,
       "cash_terms":{"kind":"all_cash","previous_session":LAST,
                     "usd_per_share":"12.50","notice":"https://www.nasdaqtrader.com/test-only"}}


def read(path):
    return json.loads((ROOT / path).read_text())


class RegisterTests(unittest.TestCase):
    def test_only_reviewed_all_cash_terms_are_accepted(self):
        def read_terms(row):
            payload={"schema":"midas.symbol_lifecycle_review.v1","retired":{"TEST":row}}
            with patch.object(Path,"read_text",return_value=json.dumps(payload)):
                return cash_rights._terms.__wrapped__()
        self.assertEqual(read_terms(ROW),{"TEST":ROW})
        self.assertEqual(read_terms({"reason":"acquired"}),{})
        for change in ({"source":"https://invalid.example/"},
                       {"successor":"OTHER"}, {"exclude_from":LAST},
                       {"cash_terms":{**ROW["cash_terms"],"usd_per_share":"0"}},
                       {"cash_terms":{**ROW["cash_terms"],"kind":"mixed"}},
                       {"cash_terms":{**ROW["cash_terms"],"notice":"https://invalid.example/"}}):
            with self.assertRaises(ValueError):
                read_terms({**ROW,**change})


class RightsTests(unittest.TestCase):
    def setUp(self):
        mocked = patch.object(cash_rights, "_terms", return_value={"TEST":ROW})
        mocked.start()
        self.addCleanup(mocked.stop)
        stamp = patch.object(cash_rights,"_timestamp",return_value=DAY+"T22:00:00+00:00")
        stamp.start()
        self.addCleanup(stamp.stop)

    def test_only_exact_verified_lots_and_no_double_count(self):
        for field in ("shares", "quantity", None):
            lot = {field: 2.5} if field else 2.5
            book = {"cash":45., "positions":{"TEST":lot, "KEEP":10.}}
            with self.assertRaises(ValueError):
                cash_rights.recognize(book, DAY, "2026-12-18")
            self.assertEqual(cash_rights.recognize(book, DAY, LAST), {"TEST"})
            self.assertEqual(cash_rights.recognize(book, DAY, LAST), set())
            self.assertEqual(book["positions"], {"KEEP":10.})
            self.assertEqual(book["cash"],45.)
            self.assertEqual(cash_rights.value(book,NEXT),31.25)
            self.assertEqual(cash_rights.value(book,NEXT,fx=1.25),25.)
            self.assertEqual(book["cash_rights"]["TEST"]["trades_executed"],0)
            for key, value in (("fixed_usd","92.00"),("cash_credited",31.25),("original_position",200)):
                corrupt = copy.deepcopy(book)
                corrupt["cash_rights"]["TEST"][key]=value
                with self.assertRaises(ValueError):
                    cash_rights.value(corrupt,NEXT)
            book["positions"]["TEST"]=lot
            with self.assertRaises(ValueError):
                cash_rights.recognize(book, DAY, LAST)

    def test_missing_terms_and_nonpositive_or_new_lots_never_supply_prices(self):
        for bad in (0,-1,float("nan"),{"shares":5,"entry_date":DAY}):
            book={"positions":{"TEST":bad}}
            with self.assertRaises(ValueError):
                cash_rights.recognize(book,DAY,LAST)
            self.assertIn("TEST",book["positions"])
        held={"positions":{"OTHER":4.}}
        self.assertEqual(cash_rights.recognize(held,DAY,LAST),set())
        self.assertEqual(held,{"positions":{"OTHER":4.}})

    def test_both_monthly_engines_keep_capital_and_do_not_spend_the_claim(self):
        from capital_cycle import engine as capital
        from buy_the_dip_strategy import engine as dip
        for key, engine in (("capital_cycle",capital),("buy_the_dip_strategy",dip)):
            cfg = read(key+"/config.json")
            state=read(key.removesuffix("_strategy")+"_state/ledger.json")
            state.update(last_session=LAST,positions={"TEST":{"quantity":2.5}},cash=100.,pending=None)
            new,_=engine.advance(cfg,{},DAY,100.,state=state)
            self.assertEqual(new["nav"],131.25)
            self.assertEqual(new["cash"],100.)
            self.assertFalse(new["positions"])
            self.assertEqual(state["positions"]["TEST"]["quantity"],2.5)
            later,_=engine.advance(cfg,{},NEXT,100.,state=new)
            self.assertEqual(later["nav"],131.25)

    def test_weekly_ml_does_not_pause_or_invent_sale(self):
        from weekly_ml.daily import process_day
        state=read("weekly_ml_daily_state/ledger.json")
        state["last_session"]=LAST
        for book in state["strategies"].values():
            book.update(positions={"TEST":{"shares":2.5}},pending=[],cash=100.,equity=[{"date":LAST,"nav":132.}])
            book.pop("paused_missing_quotes",None)
        new,_=process_day(read("weekly_ml/config.json"),state,DAY,{},previous_session=LAST,week_end=True)
        for name, book in new["strategies"].items():
            self.assertEqual(book["nav"],131.25)
            self.assertNotIn("paused_missing_quotes",book)
            self.assertEqual(book["trades"],state["strategies"][name]["trades"])
            self.assertFalse(book["positions"])

    def test_tfg_converts_last_lot_without_an_exit_fill(self):
        from tfg_ahp.forward import mark_close, ENGINE
        state=read("tfg_state/ledger.json")
        state["forward_book"]={"positions":{"TEST":{"quantity":2.5}}, "engine":ENGINE, "cash":100.,
                               "last_mark_session":LAST,"status":"open","signal_date":LAST,
                               "entry_date":LAST,"stop_observed_date":None,"nav_before":132.,"operations":[]}
        new,_=mark_close(state,read("tfg_ahp/config.json"),DAY,LAST,{},week_end=True)
        book=new["forward_book"]
        self.assertEqual(book["cash"],100.)
        self.assertEqual(book["operations"],[])
        self.assertEqual(book["closed_trade"]["status"],"corporate_conversion_only")
        self.assertEqual(book["closed_trade"]["nav_after"],131.25)
        self.assertFalse(book["positions"])

    def test_classic_books_and_independent_debate_ledger(self):
        from classic_sp500.run import settle
        from multi_agent import run as debate
        state=read("classic_sp500_state/ledger.json")
        state["last_session"]=LAST
        for book in state["books"].values():
            book.update(positions={"TEST":{"shares":2.5}},pending={},cash=100.,equity=[{"date":LAST,"nav":132.}])
            book.pop("paused_missing_quotes",None)
            book["events"]=[]
            book["receivables"]={}
        result,_=settle(read("classic_sp500/config.json"),state,DAY,LAST,{})
        for book in result["books"].values():
            self.assertEqual(book["nav"],131.25)
            self.assertEqual(book["cash"],100.)
            self.assertFalse(book["positions"])
        book=debate.blank()
        book.update(cash=100.,holdings={"TEST":2.5},status="prospective_paper",last_session=LAST,
                    history=[{"session":LAST,"nav":132.}],source_chain=[{"session":LAST,"sha256":"a"*64}])
        book["state_sha256"]=debate.sha(book)
        snapshot={"base":{"session":DAY},"bars":{},"effective_sha256":"a"*64}
        result=debate.step(book,DAY,snapshot,now=datetime(2026,12,22,22,tzinfo=timezone.utc))
        self.assertEqual(result["history"][-1]["nav"],131.25)
        self.assertEqual(result["cash"],100.)
        self.assertFalse(result["holdings"])

    def test_gs_next_cash_merger_keeps_sizing_evidence(self):
        import sys
        sys.path.insert(0,str(ROOT/"scripts"))
        self.addCleanup(sys.path.remove,str(ROOT/"scripts"))
        import gs_quant_paper as gs
        book=gs.blank()["books"]["GS-02"]
        book.update(cash=100.,positions={"TEST":2.5},last_session=LAST,history=[{"date":LAST,"nav":132.}])
        with patch.object(gs,"unavailable_symbols",return_value={"TEST"}):
            required,weights,scope=gs.execution_scope("GS-02",book["positions"],{"TEST":.09,"IBM":.09},DAY,LAST)
            self.assertEqual(required,{"IBM"})
            self.assertEqual(weights,{"IBM":.09})
            self.assertEqual(scope["reserved_claims"],{"TEST":"31.25"})
            result=gs.advance_book("GS-02",book,DAY,LAST,NEXT,datetime(2026,12,22,22,tzinfo=timezone.utc),
                                   {"bars":{},"effective_sha256":"b"*64},[],{},{"TEST","IBM"})
        self.assertEqual(result["history"][-1]["nav"],131.25)
        self.assertEqual(result["cash"],100.)
        self.assertFalse(result["trades"])
        self.assertFalse(result["positions"])

    def test_genetic_carries_right_without_stop_or_missing_bar(self):
        from AGENTE.genetic_invest_agent.forward_portfolio import settle_observed_close
        state={"cash":100., "positions":{"TEST":{"shares":2.5,"entry_date":LAST}},
               "last_session":LAST, "equity_history":{LAST:132.}, "trades":[],
               "preopen_inventory":{DAY:{"TEST":2.5}}, "pending":{"buys":{},"sells":[]}}
        marked=settle_observed_close(state,DAY,{}, {}, [])
        self.assertEqual(marked["equity_history"][DAY],131.25)
        self.assertEqual(marked["cash"],100.)
        self.assertEqual(marked["trades"],[])
        self.assertFalse(marked["positions"])

    def test_intraday_fund_values_without_creating_closing_sale(self):
        from timesfm_strategy.daily_run import process_session
        state=read("timesfm_daily_state/ledger.json")
        state.update(last_session=LAST, equity=[{"date":LAST,"nav":132.}])
        for book in state["books"].values():
            book.update(positions={"TEST":{"shares":2.5}},cash=100.,pending=[],equity=[{"date":LAST,"nav":132.}])
        new,_=process_session(state,read("timesfm_strategy/config-daily.json"),DAY,LAST,{},fx_entry=1.1,fx_mark=1.25)
        for key, book in new["books"].items():
            self.assertEqual(book["cash"],100.)
            self.assertEqual(book["nav"],125.)
            self.assertFalse(book["positions"])
            self.assertEqual(book["trades"],state["books"][key]["trades"])

    def test_timesfm_carries_usd_claim_at_evidenced_fx_only(self):
        from timesfm_strategy.run import process_day
        state=read("timesfm_state/ledger.json")
        state.update(last_session=LAST,last_signal_session=LAST,equity=[{"date":LAST,"nav":132.}])
        for book in state["books"].values():
            book.update(positions={"TEST":{"shares":2.5}}, cash=100., pending=[],equity=[{"date":LAST,"nav":132.}])
        new,_=process_day(state,read("timesfm_strategy/config.json"),DAY,LAST,{},fx_entry=1.1,fx_mark=1.25,week_end=True)
        for book in new["books"].values():
            self.assertEqual(book["cash"],100.)
            self.assertEqual(book["nav"],125.)
            self.assertFalse(book["positions"])
            self.assertFalse(book.get("pending_exit"))
