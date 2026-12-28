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
        self.assertEqual(open_rendezvous_target(self.prepare,self.market,self.lock),
                         self.open+timedelta(minutes=2))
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


    def test_suspended_target_only_and_neutral_pairs_do_not_resize(self):
        from unittest.mock import patch
        with patch.object(gs, "unavailable_symbols", return_value={"KO"}):
            for slot in ("GS-01","GS-02","GS-03","GS-05"):
                required,weights,scope=gs.execution_scope(slot,{"AAPL":10},{"KO":.09,"IBM":.09},"2026-12-21")
                self.assertEqual(required,{"AAPL","IBM"})
                self.assertEqual(weights,{"IBM":.09})
                self.assertEqual(scope["excluded_targets"],["KO"])
            required,weights,scope=gs.execution_scope("GS-04",{},
                {"KO":.09,"PEP":-.09,"V":.09,"MA":-.09},"2026-12-21")
            self.assertEqual(required,{"V","MA"})
            self.assertEqual(weights,{"V":.09,"MA":-.09})
            self.assertEqual(scope["excluded_targets"],["KO","PEP"])
            self.assertEqual(gs.execution_scope("GS-SPY",{},{"SPY":.90},"2026-12-21")[1],{"SPY":.90})

    def test_suspension_converts_only_verified_mktx_lot_and_preserves_signal(self):
        from market_data import mktx
        from market_data.health import classify_missing
        opening=datetime(2026,12,21,14,30,tzinfo=UTC)
        market={"session":mktx.SUSPENDED,"previous":mktx.CLOSED,"open":opening,
                "close":opening+timedelta(hours=6,minutes=30)}
        prep=opening-timedelta(minutes=40)
        b=self.state["books"]["GS-01"]
        b.update(positions={"MKTX":52.727273,"AAPL":1.0}, last_session=mktx.CLOSED,
                 history=[{"date":"2026-12-17","nav":100000.},{"date":mktx.CLOSED,"nav":100500.}])
        signal=b["pending"]
        signal.update(signal_session=mktx.CLOSED, target_session=mktx.SUSPENDED,
                      issued_at_utc="2026-12-19T02:45:00+00:00",weights={"MKTX":.09,"MSFT":.09})
        del signal["sha256"]
        signal["sha256"]=gs.sha(signal)
        self.source["base"].update(session=mktx.CLOSED,requested_symbols=["MKTX","AAPL","MSFT"])
        self.source["last_captured_at_utc"]="2026-12-19T00:00:00Z"
        self.source["bars"]["MKTX"]={"close":167.12}
        before=copy.deepcopy(b)
        lanes=freeze_cohort(self.state,self.source,market,prep)
        self.assertTrue(lanes["GS-01"]["ready"])
        self.assertEqual(lanes["GS-01"]["suspended_symbols"],["MKTX"])
        self.assertEqual(lanes["GS-01"]["reserved_claims"],{"MKTX":"8805.45"})
        self.assertEqual(lanes["GS-01"]["required_tickers"],["AAPL","MSFT"])
        track={"session":mktx.CLOSED,"status":"recorded","holdings":["MKTX","AAPL"],"orders":[]}
        plan=clock_plan(prep,market,{"IL-013":track},"b"*40,gs_lanes=lanes)
        self.assertEqual(plan["slots"]["IL-013"]["monitor_tickers"],["AAPL"])
        self.assertEqual(plan["slots"]["IL-013"]["holdings_count"],2)
        self.assertNotIn("MKTX",gs.unavailable_symbols(mktx.CLOSED))
        self.assertIn("MKTX",classify_missing(mktx.SUSPENDED,["MKTX"])["corporate_unavailable"])
        with self.assertRaises(ValueError):
            mktx.recognize("GS-01",b,mktx.SUSPENDED,prep)
        with self.assertRaises(ValueError):
            mktx.recognize("GS-01",{**b,"positions":{"MKTX":52.7}},mktx.SUSPENDED,market["close"])
        # A missing non-merged holding must still block valuation.
        source={"bars":{},"effective_sha256":"a"*64}
        args=("GS-01",b,mktx.SUSPENDED,mktx.CLOSED,"2026-12-22",market["close"],source,[],{},set(self.source["bars"]))
        with self.assertRaisesRegex(ValueError,"Held quote"):
            gs.advance_book(*args)
        source["bars"]["AAPL"]={"open":100.,"close":102.,"dividend":0.}
        new=gs.advance_book(*args)
        self.assertEqual(b,before)
        self.assertEqual(new["history"][:-1],before["history"])
        self.assertEqual(new["history"][-1]["opening_execution"]["reason"],"no_observed_open_execution")
        self.assertEqual(new["history"][-1]["opening_execution"]["suspended_symbols"],["MKTX"])
        self.assertAlmostEqual(new["history"][-1]["nav"],b["cash"]+102+8805.45)
        self.assertEqual(new["positions"],{"AAPL":1.})
        self.assertEqual(new["cash"],before["cash"])
        self.lock, self.market, self.now = plan, market, opening+timedelta(minutes=4)
        quotes={t:{"price":100., "quote_at_utc":"2026-12-21T14:33:00Z",
                   "observed_at_utc":"2026-12-21T14:33:30Z"} for t in ("AAPL","MSFT","MKTX")}
        self.assertEqual(self.settle(quotes={"AAPL":quotes["AAPL"]})[0],{})
        result, evidence=self.settle(quotes=quotes)
        traded=result[LEDGER]["books"]["GS-01"]
        receipt=traded["forward_executions"][mktx.SUSPENDED]
        self.assertEqual(evidence["GS-01"]["fills"],2)
        self.assertEqual(receipt["target_weights"],{"MSFT":.09})
        self.assertEqual(receipt["opening_nav"],90100.+8805.45)
        self.assertEqual(receipt["signal_sha256"],signal["sha256"])
        self.assertEqual(traded["signals"],before["signals"])
        self.assertEqual(traded["positions"]["MKTX"],52.727273)
        self.assertNotIn("MKTX",receipt["quote_evidence"])
        self.assertEqual([x["ticker"] for x in traded["trades"]],["AAPL","MSFT"])
        self.assertEqual(self.settle(state=result[LEDGER],quotes=quotes)[0],{})
        source["bars"]["MSFT"]={"open":100.,"close":102.,"dividend":0.}
        closed=gs.advance_book("GS-01",traded,*args[2:])
        self.assertNotIn("MKTX",closed["positions"])
        self.assertEqual(closed["cash"],traded["cash"])
        self.assertEqual(mktx.verified_amount("GS-01",closed,mktx.SUSPENDED),8805.45)
        self.assertEqual(closed["history"][-1]["opening_execution"]["status"],"observed")
        self.assertEqual(closed["history"][-1]["opening_execution"]["excluded_targets"],["MKTX"])
        self.assertAlmostEqual(closed["history"][-1]["nav"],traded["cash"]+102*traded["positions"]["MSFT"]+8805.45)
        for key,value in (("reserved_claims",{"MKTX":"9900.00"}),("target_weights",{"MSFT":.18}),
                          ("suspended_symbols",[]),("excluded_targets",[]),("opening_nav",110000.)):
            changed=copy.deepcopy(traded)
            changed["forward_executions"][mktx.SUSPENDED][key]=value
            with self.assertRaises(ValueError):
                gs.advance_book("GS-01",changed,*args[2:])
        bad=copy.deepcopy(self.state)
        bad["books"]["GS-01"]["positions"]["MKTX"]=1.
        self.assertFalse(freeze_cohort(bad,self.source,market,prep)["GS-01"]["ready"])
        self.assertEqual(new["signals"],before["signals"])
        self.assertFalse(new["trades"])
        self.assertEqual(gs.advance_book("GS-01",new,*args[2:]),new)
        new["receivables"][mktx.ACTION]["fixed_cash"]="12345.00"
        with self.assertRaises(ValueError):
            mktx.verified_amount("GS-01",new,"2026-12-22")

    def test_classic_mktx_claim_is_isolated_only_with_its_own_receipt(self):
        from market_data import mktx
        from classic_forward_settlement import classic_claims_allow_forward
        from build_operations_audit import corporate_events
        lot={"cost":14475.288600795298,"dividends":0.,"entry_date":"2026-12-17",
             "entry_price":167.02347244262694,"shares":86.579614,
             "stop":153.6615946472168,"target":192.07699330902096}
        b={"cash":400.,"positions":{"MKTX":lot},"pending":{},"events":[],"trades":[],
           "equity":[{"date":"2026-12-17"},{"date":"2026-12-18"}]}
        now=datetime(2026,12,21,23,tzinfo=UTC)
        mktx.recognize("macd_12_26_9",b,mktx.SUSPENDED,now)
        mktx.recognize("macd_12_26_9",b,mktx.SUSPENDED,now)
        self.assertEqual(len(b["events"]),1)
        self.assertEqual(b["cash"],400.)
        self.assertEqual(b["trades"],[])
        self.assertEqual(corporate_events(b),[("MKTX",None,b["events"][0])])
        self.assertTrue(classic_claims_allow_forward("IL-013",b,mktx.SUSPENDED))
        self.assertFalse(classic_claims_allow_forward("IL-015",b,mktx.SUSPENDED))
        b["receivables"][mktx.ACTION]["fixed_cash"]="0.01"
        self.assertFalse(classic_claims_allow_forward("IL-013",b,mktx.SUSPENDED))

if __name__=="__main__":
    unittest.main()
