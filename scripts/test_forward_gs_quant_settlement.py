"""GS cohort rebalances require a pre-open lock and actual fresh paper quotes."""
import copy
import unittest
from datetime import datetime, timedelta, timezone

import gs_quant_paper as gs
from forward_gs_quant_settlement import freeze_cohort, settle_gs, LEDGER
from operational_clock import budgeted_quote_targets, clock_plan, open_rendezvous_target

UTC=timezone.utc


class GSObservedOpenTest(unittest.TestCase):
    def setUp(self):
        self.open=datetime(2026,12,7,14,30,tzinfo=UTC)
        self.market={"session":"2026-12-07","previous":"2026-12-04",
                     "open":self.open,"close":self.open+timedelta(hours=6,minutes=30)}
        self.prepare=self.open-timedelta(minutes=20)
        self.now=self.open+timedelta(minutes=4)
        self.state=gs.blank()
        book=self.state["books"]["GS-01"]
        book.update(cash=90000.,positions={"AAPL":100.},last_session="2026-12-04",
                    history=[{"date":"2026-12-04","nav":100000.}],status="paper_signal_frozen")
        signal={"signal_session":"2026-12-04","target_session":"2026-12-07",
                "issued_at_utc":"2026-12-04T22:00:00+00:00",
                "weights":{"MSFT":.45},"source_hashes":[]}
        signal["sha256"]=gs.sha(signal)
        book.update(pending=signal,signals=[signal])
        self.source={"base":{"session":"2026-12-04","requested_symbols":["AAPL","MSFT","SPY"]},
                     "bars":{"AAPL":{"close":100.},"MSFT":{"close":100.},"SPY":{"close":100.}},
                     "last_captured_at_utc":"2026-12-05T00:00:00+00:00","view_sha256":"a"*64}
        lanes=freeze_cohort(self.state,self.source,self.market,self.prepare)
        self.lock=clock_plan(self.prepare,self.market,{},"b"*40,gs_lanes=lanes)
        self.quotes={t:{"price":100.,"quote_at_utc":"2026-12-07T14:33:00Z",
                        "observed_at_utc":"2026-12-07T14:33:30Z"} for t in ("AAPL","MSFT")}

    def settle(self,state=None,quotes=None,now=None,omitted=None):
        return settle_gs(self.lock,now or self.now,self.market,
                         self.quotes if quotes is None else quotes,
                         read=lambda path:copy.deepcopy(state or self.state),
                         original=lambda commit,path:copy.deepcopy(self.state),omitted=omitted)

    def test_frozen_plan_uses_shared_open_watcher_and_budget(self):
        lane=self.lock["gs_lanes"]["GS-01"]
        self.assertTrue(lane["ready"])
        self.assertEqual(lane["required_tickers"],["AAPL","MSFT"])
        self.assertEqual(open_rendezvous_target(self.prepare,self.market,self.lock),self.now)
        requested,omitted=budgeted_quote_targets(self.lock,limit=1,now=self.now,market=self.market)
        self.assertEqual(requested,set())
        self.assertIn("GS-01",omitted)
        self.assertEqual(self.settle(omitted=omitted)[1]["GS-01"]["status"],"quote_capacity_blocked")
        requested,omitted=budgeted_quote_targets(self.lock,limit=2,now=self.now,market=self.market)
        self.assertEqual(requested,{"AAPL","MSFT"})
        self.assertFalse(omitted)

    def test_fresh_quotes_rebalance_once_without_backdating(self):
        changes,results=self.settle()
        self.assertEqual(results["GS-01"],{"status":"settled_native_paper","fills":2})
        book=changes[LEDGER]["books"]["GS-01"]
        self.assertEqual(book["positions"],{"MSFT":450.})
        self.assertIsNone(book["pending"])
        self.assertEqual(book["last_session"],"2026-12-04")
        self.assertEqual(book["forward_executions"]["2026-12-07"]["prior_close_positions"],{"AAPL":100.})
        self.assertTrue(all(x["execution"]=="forward_observed_paper" for x in book["trades"]))
        repeated,again=self.settle(state=changes[LEDGER])
        self.assertEqual(repeated,{})
        self.assertEqual(again["GS-01"]["status"],"already_settled")

    def test_missing_stale_late_changed_or_split_like_quotes_do_not_fill(self):
        missing={"AAPL":self.quotes["AAPL"]}
        self.assertEqual(self.settle(quotes=missing)[1]["GS-01"]["status"],"awaiting_fresh_quotes")
        self.assertEqual(self.settle(now=self.open+timedelta(minutes=31))[1]["GS-01"]["status"],"opening_window_missed")
        stale=copy.deepcopy(self.quotes);stale["MSFT"]["quote_at_utc"]="2026-12-07T14:30:00Z"
        self.assertEqual(self.settle(quotes=stale)[1]["GS-01"]["status"],"awaiting_fresh_quotes")
        split=copy.deepcopy(self.quotes);split["MSFT"]["price"]=50.
        self.assertEqual(self.settle(quotes=split)[1]["GS-01"]["status"],"corporate_action_review_required")
        changed=copy.deepcopy(self.state);changed["books"]["GS-01"]["cash"]-=1
        self.assertEqual(self.settle(state=changed)[1]["GS-01"]["status"],"source_changed")

    def test_close_and_recovery_credit_dividends_to_prior_holders_only(self):
        changes,_=self.settle(); book=changes[LEDGER]["books"]["GS-01"]
        close_source={"effective_sha256":"c"*64,"bars":{
            "AAPL":{"open":100.,"close":100.,"dividend":1.,"split":0.},
            "MSFT":{"open":100.,"close":100.,"dividend":10.,"split":0.}}}
        next_book=gs.advance_book("GS-01",book,"2026-12-07","2026-12-04","2026-12-08",
                                  datetime(2026,12,7,23,tzinfo=UTC),close_source,[],{},set())
        self.assertAlmostEqual(next_book["cash"],book["cash"]+100.)
        self.assertEqual(next_book["history"][-1]["opening_execution"]["status"],"observed")
        self.assertEqual(next_book["trades"],book["trades"])
        recovered=gs.recover_missed_mark("GS-01",book,"2026-12-07",
                                         datetime(2026,12,8,15,tzinfo=UTC),close_source)
        self.assertAlmostEqual(recovered["cash"],book["cash"]+100.)
        self.assertEqual(recovered["trades"],book["trades"])
        self.assertEqual(recovered["history"][-1]["opening_execution"]["status"],"observed")
        damaged=copy.deepcopy(book)
        damaged["trades"].pop()
        with self.assertRaisesRegex(ValueError,"fills do not match"):
            gs.advance_book("GS-01",damaged,"2026-12-07","2026-12-04","2026-12-08",
                            datetime(2026,12,7,23,tzinfo=UTC),close_source,[],{},set())
        damaged=copy.deepcopy(book)
        damaged["positions"]["MSFT"]+=1
        with self.assertRaisesRegex(ValueError,"accounting or quote evidence"):
            gs.advance_book("GS-01",damaged,"2026-12-07","2026-12-04","2026-12-08",
                            datetime(2026,12,7,23,tzinfo=UTC),close_source,[],{},set())

    def test_short_pair_rebalance_keeps_signed_weights_and_costs(self):
        state=copy.deepcopy(self.state)
        b=state["books"]["GS-04"]
        b.update(last_session="2026-12-04",history=[{"date":"2026-12-04","nav":100000.}],
                 status="paper_signal_frozen")
        signal={"signal_session":"2026-12-04","target_session":"2026-12-07",
                "issued_at_utc":"2026-12-04T22:00:00+00:00",
                "weights":{"AAPL":.09,"MSFT":-.09},"source_hashes":[]}
        signal["sha256"]=gs.sha(signal);b.update(pending=signal,signals=[signal])
        lanes=freeze_cohort(state,self.source,self.market,self.prepare)
        lock=clock_plan(self.prepare,self.market,{},"b"*40,gs_lanes=lanes)
        changed,result=settle_gs(lock,self.now,self.market,self.quotes,
                                read=lambda _:copy.deepcopy(state),original=lambda *_:copy.deepcopy(state))
        book=changed[LEDGER]["books"]["GS-04"]
        self.assertEqual(result["GS-04"]["fills"],2)
        self.assertEqual(book["positions"],{"AAPL":90.,"MSFT":-90.})
        self.assertLess(book["cash"],100000.)

    def test_one_missing_book_does_not_block_independent_benchmark(self):
        state=copy.deepcopy(self.state); b=state["books"]["GS-SPY"]
        b.update(last_session="2026-12-04",history=[{"date":"2026-12-04","nav":100000.}],
                 status="paper_signal_frozen")
        signal={"signal_session":"2026-12-04","target_session":"2026-12-07",
                "issued_at_utc":"2026-12-04T22:00:00+00:00",
                "weights":{"SPY":.9},"source_hashes":[]}
        signal["sha256"]=gs.sha(signal); b.update(pending=signal,signals=[signal])
        lock=clock_plan(self.prepare,self.market,{},"b"*40,
                        gs_lanes=freeze_cohort(state,self.source,self.market,self.prepare))
        quotes={"SPY":{"price":100.,"quote_at_utc":"2026-12-07T14:33:00Z",
                       "observed_at_utc":"2026-12-07T14:33:30Z"}}
        changed,results=settle_gs(lock,self.now,self.market,quotes,
                                  read=lambda _:copy.deepcopy(state),original=lambda *_:copy.deepcopy(state))
        self.assertEqual(results["GS-01"]["status"],"awaiting_fresh_quotes")
        self.assertEqual(results["GS-SPY"]["status"],"settled_native_paper")
        self.assertEqual(changed[LEDGER]["books"]["GS-01"],state["books"]["GS-01"])
        self.assertEqual(changed[LEDGER]["books"]["GS-SPY"]["positions"],{"SPY":900.})


if __name__=="__main__":
    unittest.main()
