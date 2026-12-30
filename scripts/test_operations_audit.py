"""Offline regression for the audited operations evidence exporter."""
import unittest
from collections import Counter
from build_operations_audit import MODELLED_EXIT_BASES, build, normalize_ledger, rule_reason, price_history, pending_signals, live_book, buy_the_dip_monitor, buy_dip_universe, classic_open_incidents, read

class OperationsAuditTests(unittest.TestCase):
    def test_timesfm_fees_follow_the_observed_lot_through_sale(self):
        for daily in (True, False):
            source = "timesfm_daily_state/ledger.json" if daily else "timesfm_state/ledger.json"
            action = "type" if daily else "event"
            buy = {"date":"2026-12-28", "ticker":"HIG", action:"buy",
                   "entry_eur" if daily else "price_eur":100., "shares":2.,
                   "execution":"forward_observed_paper"}
            sell = {"date":"2026-12-29", "ticker":"HIG", action:"sell",
                    "price_eur":105., "execution":"forward_observed_preclose"}
            position = {"entry_date":buy["date"], "shares":2., "cost_eur":200.2,
                        "entry_price_eur":100.}
            book = {"events":[buy], "positions":{"HIG":position}}
            self.assertAlmostEqual(normalize_ledger(book,source)[buy["date"]][0]["fee"], .2)
            trade = {"ticker":"HIG", "entry_date":buy["date"], "exit_date":sell["date"],
                     "shares" if daily else "shares_at_exit":2.,
                     "entry_cost_eur" if daily else "buy_cost_eur":200.2,
                     "sale_eur" if daily else "sell_proceeds_eur":209.79}
            closed = {"events":[buy,sell], "positions":{}, "trades":[trade]}
            actions = normalize_ledger(closed,source)
            self.assertAlmostEqual(actions[buy["date"]][0]["fee"], .2)
            self.assertAlmostEqual(actions[sell["date"]][0]["fee"], .21)
            self.assertEqual(actions[sell["date"]][0]["quantity"], 2.)
            closed["trades"].append(trade)
            self.assertTrue(all(row["fee"] is None for rows in
                normalize_ledger(closed,source).values() for row in rows))

    def test_timesfm_fee_requires_actual_matching_cost_and_unique_event(self):
        event = {"date":"2026-12-28", "ticker":"TFC", "event":"buy",
                 "price_eur":100., "shares":2., "execution":"forward_observed_paper"}
        pos = {"entry_date":event["date"], "entry_price_eur":100., "shares":2., "cost_eur":200.2}
        def fees(events, p):
            book = {"events":events,"positions":{"TFC":p}}
            rows = normalize_ledger(book,"timesfm_state/ledger.json")[event["date"]]
            return [row["fee"] for row in rows]
        for field, wrong in [("entry_date","2026-12-24"), ("shares",3.), ("cost_eur",None),
                             ("cost_eur",200.25), ("entry_price_eur",99.)]:
            self.assertEqual(fees([event],{**pos,field:wrong}), [None])
        self.assertEqual(fees([event,event],pos), [None,None])
        self.assertEqual(fees([{**event,"quantity":3.}],pos), [None])
        self.assertEqual(fees([{**event,"price":90.}],pos), [None])
        self.assertEqual(fees([{**event,"execution":"simulated"}],pos), [None])
        self.assertEqual(fees([{**event,"fee":.17}],pos), [.17])

    def test_classic_realized_return_reconciles_cost_and_net_sale_proceeds(self):
        ledger,_=read("classic_sp500_state/ledger.json")
        book=ledger["books"]["genetic_frozen"]
        actions=normalize_ledger(book,"classic_sp500_state/ledger.json")
        trade=next(t for t in book["trades"] if t["ticker"]=="IDXX"
                   and t["entry_date"]=="2026-10-15" and t["exit_date"]=="2026-11-19")
        buy=next(a for a in actions[trade["entry_date"]] if a["ticker"]=="IDXX" and a["side"]=="buy")
        sell=next(a for a in actions[trade["exit_date"]] if a["ticker"]=="IDXX" and a["side"]=="sell")
        self.assertAlmostEqual(buy["price"]*buy["quantity"]+buy["fee"],trade["entry_cost"],places=7)
        self.assertAlmostEqual(sell["price"]*sell["quantity"]-sell["fee"],trade["proceeds"],places=7)
        self.assertAlmostEqual(trade["proceeds"]-trade["entry_cost"],trade["net_pnl"]-trade["dividends"],places=7)
        # Unique open inventory also contains its actual capitalized entry fee.
        pos={"entry_date":"2026-10-15","entry_price":100.0,"shares":10.0,"cost":1001.0}
        fixture={"positions":{"ABT":pos},"events":[{"date":"2026-10-15","type":"buy","ticker":"ABT","shares":10.0}]}
        abt=normalize_ledger(fixture,"classic_sp500_state/ledger.json")["2026-10-15"][0]
        self.assertAlmostEqual(abt["price"]*abt["quantity"]+abt["fee"],pos["cost"],places=7)

    def test_classic_fee_recovery_refuses_ambiguous_quantities(self):
        from build_operations_audit import classic_execution_prices
        book={"positions":{},"events":[
            {"type":"buy","date":"2026-10-01","ticker":"ABC","shares":10},
            {"type":"buy","date":"2026-10-01","ticker":"ABC","shares":5},
            {"type":"sell","date":"2026-10-02","ticker":"ABC"}],
            "trades":[{"ticker":"ABC","entry_date":"2026-10-01","exit_date":"2026-10-02",
                       "entry_cost":1001.0,"proceeds":1098.9,"dividends":0.0,"net_pnl":97.9}]}
        fees={}
        classic_execution_prices(book,fees=fees)
        self.assertEqual(fees,{})

    @classmethod
    def setUpClass(cls):
        cls.doc=build()

    def test_buy_the_dip_monitor_shows_verified_evidence_without_fake_orders(self):
        book = {
            "last_session": "2026-11-06", "last_signal_session": "2026-10-30",
            "equity": [{"date": "2026-11-06", "nav": 109098.005961, "cash": 5284.264212}],
            "positions": {"ALGN": {"quantity": 64}, "EPAM": {"quantity": 72}},
            "pending": None,
            "events": [{"date": "2026-11-02", "type": "fill", "side": "buy", "ticker": "ALGN"}],
        }
        run = {"workflow_key": "buy_the_dip_strategy", "event": "schedule",
               "outcome": "success", "run_id": 42341099381,
               "recorded_at_utc": "2026-11-07T05:04:35+00:00"}
        status = buy_the_dip_monitor(book, read_runtime=lambda _: (run, "a"*64))
        self.assertEqual(status["mode"], "monthly_signal_daily_mark")
        self.assertEqual(status["asof"], "2026-11-06")
        self.assertEqual(status["held_tickers"], ["ALGN", "EPAM"])
        self.assertEqual(status["last_signal_session"], "2026-10-30")
        self.assertEqual(status["last_fill_session"], "2026-11-02")
        self.assertEqual(status["pending_count"], 0)
        self.assertEqual(status["nav"], 109098.01)
        self.assertEqual(status["last_run"]["run_id"], 42341099381)
        self.assertNotIn("orders", status)
        self.assertNotIn("current_price", status)
        bad = {**book, "last_session": "2026-11-09"}
        self.assertIsNone(buy_the_dip_monitor(bad, read_runtime=lambda _: (run, None)))
        no_run = buy_the_dip_monitor(book, read_runtime=lambda _: ({"outcome": "success"}, None))
        self.assertIsNone(no_run["last_run"])

    def test_verified_replay_does_not_rewrite_scheduled_failure(self):
        day = "2026-11-30"
        book = {"last_session": day, "equity": [{"date": day, "nav": 100000, "cash": 100000}],
                "positions": {}, "market_hashes": {day: "a"*64}}
        run = {"workflow_key": "buy_the_dip_strategy", "event": "schedule",
               "outcome": "failure", "run_id": 1, "recorded_at_utc": "2026-12-01T06:00:00Z",
               "verified_replay": {"session": day, "market_hash": "a"*64,
                                   "status": "verified_noop", "run_id": 2,
                                   "recorded_at_utc": "2026-12-01T13:00:00Z"}}
        monitor = buy_the_dip_monitor(book, read_runtime=lambda _: (run, None))
        self.assertEqual(monitor["last_run"]["outcome"], "failure")
        self.assertEqual(monitor["verified_replay"]["run_id"], 2)
        run["verified_replay"]["market_hash"] = "b"*64
        self.assertIsNone(buy_the_dip_monitor(book, read_runtime=lambda _: (run, None))["verified_replay"])

    def test_503_universe_is_honest_about_missing_historical_detail(self):
        ledger, _ = read("buy_the_dip_state/ledger.json")
        ledger = {**ledger, "signals": [s for s in ledger["signals"] if s.get("date") == "2026-10-30"]}
        review = buy_dip_universe(ledger)
        self.assertEqual(review["mode"], "historical_partial")
        self.assertEqual(review["decision_session"], "2026-10-30")
        self.assertEqual(review["coverage"]["universe"], 503)
        self.assertEqual(review["coverage"]["scored"], 348)
        self.assertEqual(review["coverage"]["eligible"], 42)
        self.assertEqual(review["coverage"]["selected"], 10)
        self.assertEqual(len(review["rows"]), 503)
        self.assertEqual(len({r["ticker"] for r in review["rows"]}), 503)
        self.assertEqual(sum(r["status"] == "selected" for r in review["rows"]), 10)
        self.assertEqual(sum(r["status"] == "historical_detail_missing" for r in review["rows"]), 493)
        self.assertTrue(all(r["score"] is None for r in review["rows"]
                            if r["status"] == "historical_detail_missing"))
        self.assertTrue(all("name" in r and "sector" in r for r in review["rows"]))

    def test_503_universe_complete_future_review_must_reconcile(self):
        ledger, _ = read("buy_the_dip_state/ledger.json")
        ledger = {**ledger, "signals": [s for s in ledger["signals"] if s.get("date") == "2026-10-30"]}
        archive = buy_dip_universe(ledger)
        rows = [dict(x) for x in archive["rows"]]
        selected = {row["ticker"] for row in rows if row["status"] == "selected"}
        # A synthetic complete document must still be consistent with the
        # saved signal counts and distinct historical names.
        scored_added = 348 - len(selected)
        eligible_added = 42
        others = [row for row in rows if row["ticker"] not in selected]
        for idx, row in enumerate(others):
            if idx < scored_added:
                row.update(status="eligible_not_selected" if idx < eligible_added else "rules_rejected",
                           score=70.0, valuation=60.0, quality=70.0, allocation=60.0,
                           dislocation=70.0, catalysts=3,
                           eligible=idx < eligible_added,
                           reasons=[] if idx < eligible_added else ["other_entry_rule"])
            else:
                row.update(status="missing_fundamentals")
        doc = {
            "schema_version": 1, "decision_session": "2026-10-30",
            "universe_hash": ledger["universe_hash"], "universe_count": 503,
            "scored_count": 348, "eligible_count": 42, "selected_count": 10,
            "rows": [{k: v for k, v in row.items() if k != "name"} for row in rows]
        }
        for row in doc["rows"]:
            if row["status"] == "selected":
                # Historical eligibility wasn't retained; a future review
                # records it explicitly, and its count must reconcile.
                row["eligible"] = False
        verified = buy_dip_universe(ledger, read_review=lambda path: (doc, "sha"))
        self.assertEqual(verified["mode"], "complete")
        self.assertEqual(verified["coverage"]["selected"], 10)
        self.assertEqual(len(verified["rows"]), 503)
        bad = dict(doc, scored_count=347)
        with self.assertRaises(ValueError):
            buy_dip_universe(ledger, read_review=lambda path: (bad, "sha"))

    def test_live_signals_distinguish_target_weights_from_orders_and_fills(self):
        current = {"positions": {"KEEP": {}, "EXIT": {}}, "pending": {
            "signal_date": "2026-11-05", "expected_fill_session": "2026-11-06",
            "target_weights": {"KEEP": .25, "AAPL": .15},
        }}
        signals = {row["ticker"]: row for row in pending_signals(current)}
        self.assertEqual({ticker: row["action"] for ticker, row in signals.items()},
                         {"AAPL": "buy", "EXIT": "sell", "KEEP": "rebalance"})
        self.assertEqual(signals["AAPL"]["target_weight"], .15)
        self.assertEqual(signals["AAPL"]["target_session"], "2026-11-06")
        self.assertIsNone(signals["AAPL"]["limit_price"])
        current["pending"] = {"AAPL": {"side": "buy", "signal_date": "2026-11-05", "limit_price": 221.25}}
        signals = {row["ticker"]: row for row in pending_signals(current)}
        self.assertEqual(signals["AAPL"]["limit_price"], 221.25)
        self.assertEqual(signals["KEEP"]["action"], "hold")
        self.assertIsNone(signals["KEEP"]["decision_session"])

    def test_cash_diagnostics_are_dated_and_separate_from_fills(self):
        from build_operations_audit import cash_decisions
        book = {"events": [
            {"date":"2026-12-08","type":"unfilled","side":"buy","ticker":"CBOE",
             "reason":"insufficient_cash","required_cash":15464,"available_cash":15258},
            {"date":"2026-12-08","type":"signal_discarded","side":"buy","ticker":"REGN",
             "reason":"insufficient_cash_preflight","required_cash":15464,"available_cash":0,
             "estimated_sale_proceeds":0},
            {"date":"2026-12-08","type":"buy","side":"buy","ticker":"SPY",
             "required_cash":10,"available_cash":20}],
            "pending":{"MSFT":{"side":"buy","signal_date":"2026-12-08","cash_preflight":{
                 "mode":"conditional_on_sales","allocation_count":2,"estimated_budget":15000}}}}
        rows = cash_decisions(book)
        self.assertEqual([(r["ticker"],r["stage"]) for r in rows],
                         [("CBOE","execution"),("REGN","preflight")])
        signal = pending_signals(book)[0]
        self.assertEqual(signal["funding"], "conditional_on_sales")
        self.assertEqual(signal["estimated_budget"], 15000)

    def test_paused_book_keeps_its_signal_date_when_peers_advance(self):
        book = {"equity": [{"date": "2026-11-04"}], "last_signal_session": "2026-10-30",
                "paused_missing_quotes": {"date": "2026-11-06", "reason": "unreconciled_session"}}
        track = live_book({"label": "ARIMA"}, book, "weekly_ml_daily_state/ledger.json",
                          {"last_signal_session": "2026-11-06"})
        self.assertEqual(track["decision_session"], "2026-10-30")
        self.assertEqual(track["session"], "2026-11-04")
        self.assertEqual(track["pause_date"], "2026-11-06")
        self.assertEqual(track["pause_reason"], "unreconciled_session")

    def test_classic_rejected_orders_are_exported_before_daily_nav_without_fabricated_fills(self):
        day = "2026-12-08"
        stamp = day + "T14:34:23Z"
        marker = {"session": day, "mode": "forward_observed_paper",
                  "recorded_at_utc": stamp, "fills_count": 1, "fill_tickers": ["FILLED"]}
        rejection = {"date": day, "type": "unfilled", "ticker": "INCY", "side": "buy",
                     "reason": "insufficient_cash", "required_cash": 16310.085428932225,
                     "available_cash": 15444.354531701549, "minimum_notional": 10}
        book = {
            "equity": [{"date": "2026-12-07", "nav": 100000}],
            "positions": {}, "pending": {},
            "forward_executions": {"IL-012:" + day + ":open:classic_forward_v1": marker},
            "events": [rejection, dict(rejection, date="2026-12-04"), dict(rejection, ticker="FILLED"),
                       dict(rejection, ticker="INVALID", required_cash=1),
                       dict(rejection, ticker="ZERO", available_cash=0),
                       {"date": day, "type": "unfilled_missing_open_quote", "ticker": "NOQUOTE",
                        "side": "sell", "reason": "unavailable_observed_quote"}],
        }
        incidents = classic_open_incidents(book, "2026-12-07")
        self.assertEqual([x["ticker"] for x in incidents], ["INCY", "NOQUOTE", "ZERO"])
        self.assertEqual(incidents[0]["recorded_at_utc"], stamp)
        self.assertEqual(incidents[0]["available_cash"], rejection["available_cash"])
        self.assertEqual(incidents[2]["available_cash"], 0)
        self.assertEqual(classic_open_incidents(book, "2026-12-09"), [])
        self.assertEqual(classic_open_incidents(dict(book, forward_executions={}), "2026-12-07"), [])
        track = live_book({"label": "Classic", "currency": "USD"}, book,
                          "classic_sp500_state/ledger.json", {}, key="genetic_frozen")
        self.assertEqual(track["session"], "2026-12-07")
        self.assertEqual(track["order_incidents"], incidents)
        self.assertEqual(track["executions"], [])

    def test_live_feed_covers_active_tracks_and_uses_dated_fills(self):
        signal_tracks = {}
        audit = build(signal_tracks)
        self.assertEqual(set(signal_tracks), {"IL-%03d" % n for n in (*range(10, 45), 57, 68)})
        self.assertTrue(signal_tracks["IL-042"]["session"])
        self.assertTrue(signal_tracks["IL-044"]["session"])
        track = signal_tracks["IL-011"]
        actions = next(row["actions"] for row in audit["tracks"]["IL-011"]["sessions"]
                       if row["date"] == track["session"])
        expected = [(row["ticker"], row["side"], row["price"]) for row in actions
                    if row["side"] in ("buy", "sell")]
        self.assertEqual([(r["ticker"], r["action"], r["price"]) for r in track["executions"]], expected)

    def test_manifest_has_all_65_ids_and_no_fabricated_orders(self):
        tracks=self.doc["tracks"]
        self.assertEqual(len(tracks),65)
        self.assertEqual(set(tracks),{"IL-%03d"%n for n in (*range(1,65),68)})
        self.assertEqual(self.doc["schema"],"midas_operations_audit_v1")
        for slot,track in tracks.items():
            self.assertIn(track["status"],{"partial_executions_documented",
                    "nav_only_or_no_actions","no_executed_actions_documented"})
            seen=set()
            for session in track["sessions"]:
                self.assertNotIn(session["date"],seen)
                seen.add(session["date"])
                for event in session["actions"]:
                    self.assertIn(event["side"],{"buy","sell","hold","corporate_action"})
                    self.assertIn(event["reason_basis"],{"recorded","not_recorded",
                                                       "inferred_position_continuity","engine_rule"})
                    if event["side"]=="hold":
                        self.assertIsNone(event["price"])
                        self.assertEqual(event["reason_basis"],"inferred_position_continuity")
                    if event["price"] is not None:
                        self.assertGreater(event["price"],0)

    def test_real_monthly_books_preserve_fills_and_not_confuse_signals(self):
        for slot,source,historical_count in [
                ("IL-038","capital_cycle_state/ledger.json",24),
                ("IL-039","buy_the_dip_state/ledger.json",20)]:
            rows=self.doc["tracks"][slot]["sessions"]
            fills=[event for r in rows for event in r["actions"]
                   if event["side"] in ("buy","sell")]
            ledger, _ = read(source)
            original = [e for e in ledger["events"] if e["type"]=="fill"]
            # The historical reference period is fixed; the live ledger grows.
            self.assertEqual(sum(e["date"] <= "2026-11-30" for e in original),
                             historical_count, slot)
            # Verify every live fill, including multiplicity and exact fees,
            # against the independent canonical journal; signals are excluded.
            def fingerprint(day, event):
                return (day, event["side"], event["ticker"], event["price"],
                        event["quantity"], event["fee"])
            self.assertEqual(
                Counter(fingerprint(r["date"], e) for r in rows for e in r["actions"]
                        if e["side"] in ("buy","sell")),
                Counter(fingerprint(e["date"], e) for e in original), slot)
            self.assertTrue(all(e["ticker"] and e["reason"] for e in fills))
            self.assertTrue(any("mensual" in e["reason"].lower() for e in fills))
            self.assertGreater(len(rows),10)
            self.assertGreater(len(self.doc["tracks"][slot]["prices"]),0)
            self.assertEqual(self.doc["tracks"][slot]["currency"],"USD")

    def test_weekly_ohlc_close_is_a_proxy_not_observed_execution(self):
        historical = {
            "events": [
                {"date": "2026-11-13", "ticker": "AAA", "type": "sell",
                 "shares": 2.0, "price": 104.5, "fee": .25,
                 "execution": "simulated_week_close"},
                {"date": "2026-11-13", "ticker": "BBB", "type": "sell",
                 "shares": 1.0, "price": 94.0, "fee": .12,
                 "execution": "forward_observed_paper"},
            ],
            "trades": [],
        }
        out = normalize_ledger(historical, "weekly_ml_daily_state/ledger.json")
        a, b = out["2026-11-13"]
        self.assertEqual((a["ticker"], a["price"], a["quantity"]),
                         ("AAA", 104.5, 2.0))
        self.assertEqual(a["price_basis"], "historical_week_close_proxy")
        self.assertIn("cerró todas las posiciones al terminar la semana", a["reason"])
        self.assertEqual(a["rule_source"], "weekly_ml/daily.py")
        self.assertEqual(b["price_basis"], "book_fill")
        original = normalize_ledger(historical, "classic_sp500_state/ledger.json")
        self.assertEqual(original["2026-11-13"][0]["price_basis"], "book_fill")

    def test_weekly_contingency_is_auditable_and_not_an_observed_fill(self):
        day = "2026-12-11"
        receipt = {"policy": "weekly_exit_contingency_v1", "scheduled_session": day,
                   "recorded_at_utc": "2026-12-11T23:30:00+00:00",
                   "raw_close": 110., "source": "verified_common_raw_close",
                   "bar_sha256": "a"*64}
        event = {"date": day, "ticker": "AAA", "type": "sell",
                 "shares": 2., "price": 109.945, "fee": .21989,
                 "signal_date": "2026-12-04", "execution": "simulated_week_close",
                 "contingency": receipt}
        book = {"events": [event], "trades": [], "positions": {}, "pending": [],
                "equity": [{"date": day, "nav": 100000}]}
        action = normalize_ledger(book, "weekly_ml_daily_state/ledger.json")[day][0]
        self.assertEqual(action["price_basis"], "historical_week_close_proxy")
        self.assertEqual(action["contingency"], receipt)
        self.assertIn("Contingencia", action["reason"])
        self.assertIn("No es un fill contemporáneo", action["reason"])
        track = live_book({"label": "Weekly ML", "currency": "USD"}, book,
                          "weekly_ml_daily_state/ledger.json", {}, key="lgbm_return")
        self.assertEqual(track["executions"][0]["contingency"], receipt)
        self.assertEqual(track["executions"][0]["quantity"], 2.)
        self.assertEqual(track["executions"][0]["fee"], .21989)

    def test_friday_week_close_proxies_are_not_counted_as_verified_fills(self):
        # Official 2026-11-13 paper history includes 34 retrospectively
        # modeled weekly closes across six affected strategy slots.
        actual = 0
        for slot, track in self.doc["tracks"].items():
            actions = [a for session in track["sessions"] for a in session["actions"]
                       if a["side"] in ("buy", "sell")]
            modelled = [a for a in actions
                        if a.get("price_basis") == "historical_week_close_proxy"]
            coverage = track["coverage"]
            self.assertEqual(coverage["modelled_week_close_sales"], len(modelled), slot)
            self.assertEqual(coverage["ledger_actions_excluding_week_close_proxy"],
                             len(actions) - len(modelled), slot)
            self.assertTrue(all(a["side"] == "sell" and a["price"] is not None
                                for a in modelled), slot)
            if track["source_path"] not in {"weekly_ml_daily_state/ledger.json", "weekly_ml_state/ledger.json", "timesfm_state/ledger.json"}:
                self.assertEqual(modelled, [], slot)
            if track["source_path"] == "weekly_ml_daily_state/ledger.json":
                actual += sum(session["date"] == "2026-11-13" and
                              action.get("price_basis") == "historical_week_close_proxy"
                              for session in track["sessions"] for action in session["actions"])
        self.assertEqual(actual, 34)

    def test_archived_exits_have_their_original_dates_and_explanations(self):
        cases = [("IL-022", "2026-10-16", "JCI", "terminar la semana"),
                 ("IL-037", "2026-11-18", "AEE", "límite de pérdida"),
                 ("IL-042", "2026-10-13", "TMUS", "al final de la sesión")]
        for slot, day, ticker, reason in cases:
            track = self.doc["tracks"][slot]
            row = next(s for s in track["sessions"] if s["date"] == day)
            action = next(a for a in row["actions"] if a["ticker"] == ticker and a["side"] == "sell")
            self.assertIn(reason, action["reason"], slot)
            self.assertNotEqual(action["reason_basis"], "not_recorded", slot)

    def test_no_invention_if_book_has_no_execution_events(self):
        fixture={"events":[{"date":"2026-11-02","type":"signal",
                            "ticker":"AAPL","side":"buy"}]}
        self.assertEqual(normalize_ledger(fixture,"fixture"),{})
        note,basis=rule_reason({})
        self.assertIn("no documentado",note)
        self.assertEqual(basis,"not_recorded")

    def test_missing_engine_books_are_explicit(self):
        track=self.doc["tracks"]["IL-064"]
        self.assertEqual(track["status"],"no_executed_actions_documented")
        self.assertFalse(any(x["actions"] for x in track["sessions"]))

    def test_close_quotes_are_dated_and_currency_safe(self):
        quotes=price_history()
        self.assertTrue(quotes.get("AAPL"))
        for ticker,points in list(quotes.items())[:10]:
            self.assertTrue(all(x["source"]=="dated_market_close" for x in points))
        for track in self.doc["tracks"].values():
            if track["currency"]=="EUR":
                self.assertTrue(all(not points for points in track["prices"].values()))

    def test_chart_uses_verified_revisions_and_rejects_suspended_or_tampered_bars(self):
        import hashlib, json, tempfile
        from pathlib import Path
        from market_data.snapshot import make_snapshot, write_immutable
        from market_data.revisions import append_missing
        day="2026-12-04"
        symbols=["AES","TECH","DRI","AAPL"]+[f"T{i:03d}" for i in range(499)]
        def bar(close):
            return {"date":day,"open":100.,"high":max(close,101.),"low":99.,
                    "close":close,"volume":500.,"dividend":0.,"split":0.}
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"snapshots"
            base=make_snapshot(day,symbols,{"AES":bar(100.),"AAPL":bar(100.),"SPY":bar(100.)},
                               captured_at_utc="2026-12-04T22:00:00+00:00")
            write_immutable(root,base)
            rev,_=append_missing(root,day,{"DRI":bar(101.)},captured_at_utc="2026-12-05T00:00:00+00:00")
            points=price_history(root)
            self.assertNotIn("AES",points)
            self.assertEqual(points["DRI"][0]["price"],101.)
            self.assertEqual(points["DRI"][0]["snapshot_sha256"],hashlib.sha256(rev.read_bytes()).hexdigest())
            self.assertEqual(len(points["DRI"][0]["view_sha256"]),64)
            changed=json.loads(rev.read_text()); changed["bars"]["DRI"]["close"]=100.
            rev.write_text(json.dumps(changed))
            self.assertEqual(price_history(root),{})

    def test_tfg_forward_native_open_and_exit_are_exported_without_invented_orders(self):
        def fill(day, side, price, fee):
            return {
                "date": day, "ticker": "AEE", "side": side, "quantity": 2.0,
                "price": price, "fee": fee, "execution": "forward_observed_paper",
                "idempotency_key": f"IL-037:{day}:{'open' if side == 'buy' else 'stop'}:tfg_ahp_forward_v1:AEE",
                "lock_sha256": "a" * 64, "source_commit": "b" * 40,
                "quote_at_utc": day + "T14:34:00Z",
                "observed_at_utc": day + "T14:34:02Z",
            }
        entry = fill("2026-11-16", "buy", 100.0, 0.20)
        exit_fill = fill("2026-11-18", "sell", 95.0, 0.19)
        observations = [entry, exit_fill]
        forward = {
            "status": "closed", "signal_date": "2026-11-13",
            "operations": observations,
            "closed_trade": {
                "status": "settled_forward_observed", "exit_reason": "portfolio_stop_next_open",
                "source_evidence": observations,
            },
        }
        original = {"events": [], "trades": [], "forward_book": forward}
        audited = normalize_ledger(original, "tfg_state/ledger.json")
        buys = audited["2026-11-16"]
        sells = audited["2026-11-18"]
        self.assertEqual(len(buys), 1)
        self.assertEqual(len(sells), 1)
        self.assertEqual((buys[0]["side"], sells[0]["side"]), ("buy", "sell"))
        self.assertEqual((buys[0]["price"], buys[0]["quantity"], buys[0]["fee"]),
                         (100.0, 2.0, 0.20))
        self.assertEqual((sells[0]["price"], sells[0]["quantity"], sells[0]["fee"]),
                         (95.0, 2.0, 0.19))
        self.assertEqual(sells[0]["price_basis"], "book_fill")
        self.assertEqual(sells[0]["reason_basis"], "recorded")
        self.assertIn("límite de pérdida", sells[0]["reason"])
        self.assertIn("forward_book/operations", sells[0]["evidence"])
        self.assertEqual(sells[0]["signal_date"], "2026-11-13")
        # The historical ledger and frozen NAV are never modified by the exporter.
        self.assertEqual(original["trades"], [])
        self.assertEqual(original["events"], [])

        bad = dict(exit_fill, quote_at_utc=None)
        with self.assertRaisesRegex(ValueError, "provenance"):
            normalize_ledger({"events": [], "trades": [],
                              "forward_book": dict(forward, operations=[entry, bad],
                                                   closed_trade=dict(forward["closed_trade"],
                                                                     source_evidence=[entry, bad]))},
                             "tfg_state/ledger.json")
        # A retrospective proxy is not a certified native execution.
        ignored = normalize_ledger(
            {"events": [], "trades": [],
             "forward_book": {"status": "open", "signal_date": "2026-11-13",
                              "operations": [dict(entry, execution="simulated_week_close")]}},
            "tfg_state/ledger.json")
        self.assertEqual(dict(ignored), {})

    def test_current_tfg_forward_fill_rows_reconcile_with_canonical_book(self):
        ledger, _ = read("tfg_state/ledger.json")
        forward = ledger.get("forward_book") or {}
        observations = [event for event in forward.get("operations", [])
                        if event.get("execution") == "forward_observed_paper"]
        if observations:
            sessions = {row["date"]: row["actions"]
                        for row in self.doc["tracks"]["IL-037"]["sessions"]}
            for event in observations:
                matched = [action for action in sessions[event["date"]]
                           if action["ticker"] == event["ticker"] and
                           action["side"] == event["side"]]
                self.assertEqual(len(matched), 1,
                                 (event["date"], event["ticker"], event["side"]))
                self.assertAlmostEqual(matched[0]["quantity"], event["quantity"], places=6)
                self.assertAlmostEqual(matched[0]["price"], event["price"], places=6)
                self.assertAlmostEqual(matched[0]["fee"], event["fee"], places=6)


class ClassicDecisionTraceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=build()

    def test_genetic_abt_holds_recover_shares_entry_price_market_close_and_rule(self):
        sessions=self.data["tracks"]["IL-012"]["sessions"]
        day15=next(x for x in sessions if x["date"]=="2026-10-15")
        purchase=next(x for x in day15["actions"] if x["ticker"]=="ABT" and x["side"]=="buy")
        self.assertAlmostEqual(purchase["quantity"],112.925792)
        self.assertAlmostEqual(purchase["price"],105.0525)
        self.assertEqual(purchase["reason_basis"],"engine_rule")
        self.assertIn("no conserva la lectura exacta",purchase["reason"])
        self.assertEqual(purchase["rule_source"],"classic_sp500/run.py")
        latest=next(x for x in sessions if x["date"]=="2026-11-02")
        hold=next(x for x in latest["actions"] if x["ticker"]=="ABT" and x["side"]=="hold")
        self.assertAlmostEqual(hold["quantity"],112.925792)
        self.assertAlmostEqual(hold["entry_price"],105.0525)
        self.assertAlmostEqual(hold["reference_close"],110.16000366210938,places=5)
        self.assertIsNone(hold["price"],"Market closing price is NOT a trade execution")
        self.assertEqual(hold["reason_basis"],"inferred_position_continuity")
        self.assertIn("Reglas genéticas congeladas",hold["reason"])
        self.assertIn("stop",hold["reason"])
        self.assertIn("objetivo",hold["reason"])
        self.assertIn("continuidad contable",hold["reason"])
        self.assertIn("no una señal explícita de MANTENER",hold["reason"])
        self.assertEqual(hold["rule_source"],"classic_sp500/run.py")
        older=next(x for x in sessions if x["date"]=="2026-10-16")
        old_hold=next(x for x in older["actions"] if x["ticker"]=="ABT" and x["side"]=="hold")
        self.assertAlmostEqual(old_hold["quantity"],112.925792)
        self.assertNotIn("reference_close",old_hold,"Cannot synthesize an absent market close")
        self.assertNotIn("stop vigente",old_hold["reason"],"Do not project final thresholds backwards")

    def test_final_position_shares_replay_and_buy_hold_policy(self):
        track=self.data["tracks"]["IL-010"]
        self.assertEqual(track["status"],"partial_executions_documented")
        abt=next(x for x in track["sessions"][-1]["actions"] if x["ticker"]=="ABT" and x["side"]=="hold")
        self.assertAlmostEqual(abt["quantity"],1.796036)
        self.assertAlmostEqual(abt["entry_price"],105.0525)
        self.assertIn("Equiponderación",abt["reason"])
        self.assertEqual(abt["reason_basis"],"inferred_position_continuity")


class AllStrategyOperationReconciliationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit=build()

    def test_all_65_slots_have_consistent_executable_price_coverage(self):
        self.assertEqual(len(self.audit["tracks"]),65)
        count_with_events=0
        unpriced=[]
        for slot,track in self.audit["tracks"].items():
            rows=track["sessions"]
            executions=[a for row in rows for a in row["actions"]
                        if a["side"] in {"buy","sell"}]
            if executions:count_with_events+=1
            coverage=track.get("coverage")
            if coverage is None:
                self.assertFalse(executions,"Every executed order must have a coverage record")
                continue
            self.assertEqual(coverage["executions"],len(executions),slot)
            self.assertEqual(coverage["priced_executions"]+
                             coverage["unpriced_executions"],len(executions),slot)
            actual=sum(a["price"] is None for a in executions)
            self.assertEqual(coverage["unpriced_executions"],actual,slot)
            self.assertEqual(coverage["corporate_conversions"],
                sum(a["side"]=="corporate_action" for r in rows for a in r["actions"]),slot)
            for row in rows:
                for a in row["actions"]:
                    if a["side"]=="corporate_action":
                        self.assertEqual(a["price_basis"],"not_applicable")
                        self.assertIsNone(a["price"])
                    elif a["side"] in {"buy","sell"}:
                        self.assertIn(a["price_basis"],
                           {"book_fill","position_entry","corporate_original_entry",
                            "trade_entry_cost_derived","trade_net_proceeds_derived",
                            "not_recorded"}|MODELLED_EXIT_BASES)
                        if a["price"] is None:
                            unpriced.append((slot,row["date"],a["ticker"],a["side"]))
        self.assertGreaterEqual(count_with_events,30)
        print("Operation coverage:",sum(t.get("coverage",{}).get("executions",0) for t in self.audit["tracks"].values()),
              "executions;",
              sum(t.get("coverage",{}).get("priced_executions",0) for t in self.audit["tracks"].values()),
              "priced;",
              len(unpriced),"without recovered price")
        print("Unpriced audit events, first 35:",unpriced[:35])

    def test_trade_fees_are_preserved_only_when_supported_by_source(self):
        # Buy The Dip contains directly recorded fees on every fill.
        btd = self.audit["tracks"]["IL-039"]
        executed = [a for day in btd["sessions"] for a in day["actions"]
                    if a["side"] in {"buy","sell"}]
        source, _ = read("buy_the_dip_state/ledger.json")
        recorded = [e for e in source["events"] if e["type"]=="fill"]
        self.assertEqual(sum(e["date"] <= "2026-11-30" for e in recorded),20)
        self.assertEqual(Counter(a["fee"] for a in executed),
                         Counter(e["fee"] for e in recorded))
        self.assertTrue(all(isinstance(a.get("fee"),(int,float))
                            and a["fee"] >= 0 for a in executed))
        # The classic ledger preserves cost inclusive of commission. Recover
        # the fee only where an original fill quantity and cost reconcile.
        classic = self.audit["tracks"]["IL-012"]
        purchase = next(a for day in classic["sessions"] if day["date"]=="2026-10-15"
                        for a in day["actions"] if a["side"]=="buy" and a["ticker"]=="ABT")
        ledger,_=read("classic_sp500_state/ledger.json")
        book=ledger["books"]["genetic_frozen"]
        position=book["positions"].get("ABT",{})
        if position.get("entry_date")=="2026-10-15":
            cost=position["cost"]
        else:
            closed=next(t for t in book["trades"] if t["ticker"]=="ABT"
                        and t["entry_date"]=="2026-10-15")
            cost=closed["entry_cost"]
        config,_=read("classic_sp500/config.json")
        self.assertIsNotNone(purchase["fee"])
        self.assertAlmostEqual(purchase["fee"],purchase["price"]*purchase["quantity"]*config["execution"]["commission"],places=7)
        self.assertAlmostEqual(purchase["price"]*purchase["quantity"]+purchase["fee"],cost,places=7)
        self.assertIsInstance(classic["splits"],list)

    def test_kvue_original_buy_and_conversion_are_visible_and_not_a_sale(self):
        for slot,shares,successor in [("IL-012",645.114733,94),
                                       ("IL-010",10.260274,1)]:
            book=self.audit["tracks"][slot]
            first=next(r for r in book["sessions"] if r["date"]=="2026-10-15")
            buy=next(a for a in first["actions"] if a["side"]=="buy" and a["ticker"]=="KVUE")
            self.assertAlmostEqual(buy["price"],18.389189160346984,places=7)
            self.assertAlmostEqual(buy["quantity"],shares,places=6)
            self.assertEqual(buy["price_basis"],"corporate_original_entry")
            self.assertFalse(any(a["side"]=="sell" and a["ticker"]=="KVUE"
                                 for r in book["sessions"] for a in r["actions"]))
            final=next(r for r in book["sessions"] if r["date"]=="2026-11-02")
            self.assertFalse(any(a["side"]=="hold" and a["ticker"]=="KVUE"
                                 for a in final["actions"]),
                             "KVUE was converted to KMB and cannot remain held")
            converted=next(a for a in final["actions"] if a["side"]=="corporate_action"
                           and a["ticker"]=="KVUE")
            self.assertEqual(converted["successor_ticker"],"KMB")
            self.assertEqual(converted["successor_quantity"],successor)
            self.assertIn("No es una venta",converted["reason"])
            self.assertEqual(converted["recorded_at_utc"],"2026-11-03T16:28:14+00:00")
            hold=next(a for a in final["actions"] if a["side"]=="hold" and a["ticker"]=="KMB")
            if slot=="IL-012":self.assertEqual(hold["quantity"],94)
            self.assertGreater(hold["quantity"],0)
            self.assertGreaterEqual(book["coverage"]["corporate_conversions"],1)
            self.assertEqual(book["coverage"]["unpriced_executions"],0)
            self.assertIn("KVUE",book["prices"],"Keep predecessor ticker chart available")

    def test_closed_successor_keeps_conversion_and_observed_sale_without_phantom_buy(self):
        sessions={row["date"]:row["actions"] for row in self.audit["tracks"]["IL-012"]["sessions"]}
        self.assertFalse(any(a["ticker"]=="KMB" for a in sessions["2026-10-15"]))
        held=next(a for a in sessions["2026-11-02"] if a["ticker"]=="KMB")
        self.assertIn("conversión corporativa",held["reason"])
        sales=[a for a in sessions["2026-12-23"] if a["ticker"]=="KMB"]
        self.assertEqual(len(sales),1)
        sale=sales[0]
        self.assertEqual((sale["side"],sale["quantity"]),("sell",94))
        self.assertAlmostEqual(sale["price"],101.83905438995362)
        self.assertAlmostEqual(sale["fee"],9.57287111265564)
        self.assertFalse(any(a["ticker"]=="KMB" for a in sessions["2026-12-24"]))

    def test_conversion_does_not_hide_existing_fill_or_later_repurchase(self):
        ledger={"events":[
            dict(type="buy",ticker="KMB",date="2026-10-14",shares=2,price=100),
            dict(type="corporate_merger_entitlement",date="2026-11-02",
                 action_id="KVUE_KMB_2026-11-02",successor_whole_shares=1,
                 prior_successor_position=dict(entry_date="2026-10-14"),
                 original_position=dict(entry_date="2026-10-15",entry_price=18,shares=10))],
            "trades":[dict(ticker="KMB",entry_date="2026-10-14",exit_date="2026-11-03",
                           shares=3,exit_price=102),
                      dict(ticker="KMB",entry_date="2026-11-04",exit_date="2026-11-05",
                           shares=4,entry_price=103,exit_price=104)]}
        actions=normalize_ledger(ledger,"classic_sp500_state/ledger.json")
        self.assertEqual([(a["side"],a["quantity"],a["price"]) for d in sorted(actions)
                          for a in actions[d] if a["ticker"]=="KMB"],
                         [("buy",2,100),("sell",3,102),("buy",4,103),("sell",4,104)])

    def test_cash_mergers_are_entitlements_not_successor_shares_or_sales(self):
        book=self.audit["tracks"]["IL-010"]
        day=next(r for r in book["sessions"] if r["date"]=="2026-12-02")
        for ticker in ("AES","TECH"):
            action=next(a for a in day["actions"] if a["side"]=="corporate_action" and a["ticker"]==ticker)
            self.assertIsNone(action["successor_ticker"])
            self.assertIsNone(action["successor_quantity"])
            self.assertIn("derecho de cobro pendiente",action["reason"])
            self.assertFalse(any(a["side"]=="sell" and a["ticker"]==ticker for a in day["actions"]))

    def test_every_classic_filled_trade_has_original_or_fee_backsolved_price(self):
        classic=[t for t in self.audit["tracks"].values()
                 if t.get("source_path")=="classic_sp500_state/ledger.json"]
        self.assertEqual(len(classic),11)
        for book in classic:
            for session in book["sessions"]:
                for op in session["actions"]:
                    if op["side"] in {"buy","sell"}:
                        self.assertIsNotNone(op["price"],
                          (book["source_id"],session["date"],op["ticker"],op["side"]))
                        self.assertGreater(op["price"],0)
        self.assertEqual(sum(x["coverage"]["unpriced_executions"] for x in classic),0)
