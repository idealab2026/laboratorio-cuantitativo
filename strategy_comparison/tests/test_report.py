import copy
import json
import sys
import unittest
import tempfile
import hashlib
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from report import _config_hash, _activity, build, markdown, cohort_report


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.registry = json.loads((ROOT / "registry.json").read_text(encoding="utf-8"))
        self.config = {"capital": 100000.0, "strategies": {name: {} for name in self.registry["paper_tracks"]}}
        self.now = datetime(2026, 9, 28, tzinfo=timezone.utc)

    def test_ichimoku_uses_only_own_history_from_admission(self):
        from classic_sp500 import ichimoku, run
        cfg = json.loads((ROOT.parent / "classic_sp500/config.json").read_text())
        state = run.initialize(cfg, "2026-12-29", {}, {})
        state["first_session"] = "2026-10-12"
        for name in ichimoku.BOOKS:
            state["books"][name] = run.new_book(100000.)
        weekly = json.loads((ROOT.parent / "weekly_ml/config.json").read_text())
        legacy = json.loads((ROOT.parent / "weekly_ml_state/ledger.json").read_text())

        def row(name=ichimoku.BOOK):
            doc = build(self.registry, self.config, now=self.now,
                        weekly_config=weekly, weekly_state=legacy,
                        classic_sp500_config=cfg, classic_sp500_state=state)
            self.assertEqual(len(doc["tracks"]), 65)
            return next(t for t in doc["tracks"] if t["id"] == "classic_sp500_" + name)
        waiting = row()
        self.assertIsNone(row(ichimoku.WEEKLY_BOOK)["first_session"])
        self.assertIsNone(waiting["first_session"])
        self.assertFalse(waiting["comparison_eligible"])
        self.assertIsNone(waiting["return_pct"])
        for day, nav in (("2026-12-30", 100000.), ("2026-12-31", 100200.), ("2027-01-04", 100200.)):
            state["last_session"] = day
            state["coverage"].append({"date": day, "eligible": 485, "total": 503,
                                      ichimoku.BOOK: {"eligible": 489, "total": 503}})
            if day == "2026-12-31":
                state["coverage"][-1][ichimoku.WEEKLY_BOOK] = {"eligible": 480, "total": 503}
            for name, b in state["books"].items():
                value = 100000. if name == ichimoku.WEEKLY_BOOK else nav
                b["nav"] = value
                b["equity"].append({"date": day, "nav": value})
            w = row(ichimoku.WEEKLY_BOOK)
            self.assertEqual(w["last_session"], day)
            self.assertEqual(w["first_session"], "2026-12-30")
            if day == "2026-12-30":
                self.assertIsNone(w["evaluated_universe_symbols"])
                self.assertIsNone(w["return_pct"])
            else:
                self.assertEqual(w["evaluated_universe_symbols"], 480)
                self.assertIn("2026-12-31", w["note"])
                self.assertEqual(w["return_pct"], 0.)
            r = row()
            self.assertEqual(r["first_session"], "2026-12-30")
            self.assertEqual(r["evaluated_universe_symbols"], 489)
            if day == "2026-12-30":
                self.assertIsNone(r["return_pct"])
                self.assertFalse(r["comparison_eligible"])
            else:
                self.assertEqual(r["return_pct"], .2)
                self.assertTrue(r["comparison_eligible"])

    def test_activity_uses_singular_for_one_pending_order_or_signal(self):
        order = _activity(None, [{"ticker": "ABC"}], pending_label="compras para próxima apertura")
        signal = _activity(None, [{"ticker": "XYZ"}], pending_label="señales congeladas · liquidación semanal pendiente")
        mixed = _activity({"AAA": {"shares": 10}}, [{"ticker": "BBB"}], pending_label="compras para próxima apertura")
        self.assertEqual(order["activity_label"], "1 compra para próxima apertura")
        self.assertEqual(signal["activity_label"], "1 señal congelada · liquidación semanal pendiente")
        self.assertEqual(mixed["activity_label"], "1 posición · 1 compra para próxima apertura")

    def test_missing_runs_are_explicit_and_have_no_returns(self):
        result = build(self.registry, self.config, now=self.now)
        self.assertEqual(result["counts"], {"paper_with_diary": 0, "legacy_with_diary": 0,
                                             "tfm_with_diary": 0, "weekly_ml_with_diary": 0,
                                             "weekly_ml_legacy_with_ledger": 0,
                                             "tfg_with_diary": 0, "capital_cycle_with_diary": 0,
                                             "buy_the_dip_with_diary": 0,
                                             "timesfm_with_diary": 0,
                                             "timesfm_daily_with_diary": 0,
                                             "classic_sp500_with_diary": 0,
                                             "historical_pending": len(self.registry["historical_ideas"])})
        self.assertTrue(all(item["return_pct"] is None for item in result["tracks"]))
        self.assertTrue(all(item["day_return_pct"] is None for item in result["tracks"]))
        self.assertEqual({item["id"]: item["provenance"] for item in result["tracks"]},
                         self.registry["provenance"])
        self.assertIn("TFM: red LSTM", markdown(result))
        self.assertIn("| Procedencia |", markdown(result))

    def test_paper_and_legacy_are_separate_groups(self):
        paper = {"config_hash": _config_hash(self.config), "first_session": "2026-09-28",
                 "last_session": "2026-09-29", "strategies": {
                     name: {"status": "active", "equity": [{"date": "2026-09-29", "nav": 101000.0}]}
                     for name in self.registry["paper_tracks"]}}
        legacy = {"initial_capital": 100000.0,
                  "equity_history": {"2026-02-27": 99638.0, "2026-09-25": 104382.0}}
        result = build(self.registry, self.config, paper, legacy, self.now)
        self.assertEqual(result["counts"]["paper_with_diary"], 9)
        self.assertEqual(result["counts"]["legacy_with_diary"], 1)
        old = next(x for x in result["tracks"] if x["id"] == "genetic_sp500_legacy")
        new = next(x for x in result["tracks"] if x["id"] == "genetic_frozen")
        self.assertEqual((old["first_session"], old["last_session"], old["return_pct"]),
                         ("2026-02-27", "2026-09-25", 4.382))
        self.assertEqual((new["first_session"], new["last_session"], new["return_pct"]),
                         ("2026-09-28", "2026-09-29", 1.0))
        self.assertIn("no forman una clasificación común", markdown(result))

    def test_genetic_frozen_recovery_date_is_conditional_not_a_fill(self):
        # Synthetic closed-session fixture, not the production ledger, which
        # changes every night and must not cause tomorrow's CI to fail.
        config = json.loads((ROOT.parent / "classic_sp500/config.json").read_text())
        books = {
            name: {"nav": 100000.0, "positions": {}, "pending": {},
                   "equity": [{"date": "2026-10-12", "nav": 100000.0},
                              {"date": "2026-11-17", "nav": 100000.0}]}
            for name in [*config["strategies"], "benchmark_spy"]
        }
        books["genetic_frozen"].update(
            nav=107741.70,
            positions={ticker: {} for ticker in (
                "ABT", "DRI", "IDXX", "KMB", "LH", "MNST", "SJM", "WELL")},
            outage_control={"first_trading_session": "2026-11-19"},
            receivables={"KVUE_KMB_2026-11-02": {"status": "unsettled"}},
            equity=[{"date": "2026-10-12", "nav": 100000.0},
                    {"date": "2026-11-17", "nav": 107741.70,
                     "inactive_no_fills": True,
                     "provisional_corporate_valuation": True}],
        )
        state = {
            "config_hash": _config_hash(config),
            "engine": "classic_sp500_next_open_v2",
            "first_session": "2026-10-12",
            "last_session": "2026-11-17",
            "coverage": [],
            "books": books,
        }
        report = build(self.registry, self.config, now=self.now,
                       classic_sp500_config=config, classic_sp500_state=state)
        row = next(item for item in report["tracks"]
                   if item["id"] == "classic_sp500_genetic_frozen")
        self.assertIn("Primera apertura posible (condicionada): 2026-11-19",
                      row["activity_label"])
        self.assertNotIn("Reanudación desde apertura", row["activity_label"])
        self.assertEqual(row["last_session"], "2026-11-17")
        self.assertEqual(row["open_positions_count"], 8)
        self.assertEqual(row["data_quality_status"], "provisional_corporate_receivable")
        self.assertEqual(books["genetic_frozen"]["receivables"][
            "KVUE_KMB_2026-11-02"]["status"], "unsettled")

    def test_genetic_active_outage_is_visible_and_archives_never_join_its_curve(self):
        active = {"initial_capital": 100000., "equity_history": {
            "2026-10-28": 101000., "2026-11-02": 103000.},
            "positions": {"TEST": {"shares": 10}}, "pending": {"buys": {}, "sells": []},
            "inactive_sessions": ["2026-10-29", "2026-10-30", "2026-11-02"],
            "outage_control": {"first_trading_session": "2026-11-04"}}
        row = next(x for x in build(self.registry, self.config, legacy_state=active,
                                   now=self.now)["tracks"] if x["id"] == "genetic_sp500_legacy")
        self.assertEqual(row["currency"], "USD")
        self.assertEqual(row["open_positions_count"], 1)
        self.assertAlmostEqual(row["day_return_pct"], 1.980198)
        self.assertIn("Inactividad sin operaciones", row["activity_label"])
        self.assertIn("Reanudación desde apertura: 2026-11-04", row["activity_label"])
        self.assertEqual([p["date"] for p in row["equity_history"]], sorted(active["equity_history"]))
        with tempfile.TemporaryDirectory() as directory:
            summaries = []
            for index, day in enumerate(["2026-02-27", "2026-09-29", "2026-10-12"]):
                path = Path(directory) / (str(index) + ".json")
                raw = json.dumps({"initial_capital": 100000., "equity_history": {day: 100000. + index}}).encode()
                path.write_bytes(raw)
                summaries.append(cohort_report(path, str(index), index == 2))
                self.assertEqual(summaries[-1]["source_sha256"], hashlib.sha256(raw).hexdigest())
                self.assertEqual(path.read_bytes(), raw)
            self.assertEqual([s["first_session"] for s in summaries], ["2026-02-27", "2026-09-29", "2026-10-12"])
            self.assertEqual([s["active"] for s in summaries], [False, False, True])

    def test_daily_change_uses_previous_valuation_and_preserves_first_day_unknown(self):
        paper = {"config_hash": _config_hash(self.config), "first_session": "2026-09-28",
                 "last_session": "2026-09-29", "strategies": {
                     name: {"status": "active", "equity": [
                         {"date": "2026-09-28", "nav": 100000.0},
                         {"date": "2026-09-29", "nav": 101000.0}]}
                     for name in self.registry["paper_tracks"]}}
        result = build(self.registry, self.config, paper, now=self.now)
        row = next(x for x in result["tracks"] if x["id"] == "benchmark_spy")
        self.assertEqual((row["day_return_pct"], row["return_pct"], row["currency"]), (1.0, 1.0, "USD"))
        self.assertEqual(row["equity_history"], [
            {"date": "2026-09-28", "nav": 100000.0},
            {"date": "2026-09-29", "nav": 101000.0}
        ])
        paper["strategies"]["benchmark_spy"]["equity"] = [{"date": "2026-09-29", "nav": 101000.0}]
        result = build(self.registry, self.config, paper, now=self.now)
        row = next(x for x in result["tracks"] if x["id"] == "benchmark_spy")
        self.assertIsNone(row["day_return_pct"])

    def test_foreign_paper_state_is_rejected(self):
        paper = {"config_hash": "invalid", "strategies": {name: {} for name in self.registry["paper_tracks"]}}
        with self.assertRaisesRegex(ValueError, "otra configuración"):
            build(self.registry, self.config, paper, now=self.now)
        bad = copy.deepcopy(self.registry)
        bad["historical_ideas"].append(copy.deepcopy(bad["historical_ideas"][0]))
        with self.assertRaisesRegex(ValueError, "duplicadas"):
            build(bad, self.config, now=self.now)
        bad = copy.deepcopy(self.registry)
        del bad["provenance"]["genetic_sp500_legacy"]
        with self.assertRaisesRegex(ValueError, "Procedencia incompleta"):
            build(bad, self.config, now=self.now)

    def test_tfm_adaptation_is_labelled_and_uses_separate_eur_ledger(self):
        tfm_config = {"models": ["lgbm", "mlp", "lstm", "arima"],
                      "paper_policy": {"capital": 100000.0}}
        tfm = {"config_hash": _config_hash(tfm_config), "first_session": "2026-09-28",
               "last_session": "2026-09-29", "models": {
                   name: {"nav": 100250.0, "equity": [{"date": "2026-09-29", "nav": 100250.0}]}
                   for name in tfm_config["models"]}}
        result = build(self.registry, self.config, now=self.now,
                       tfm_config=tfm_config, tfm_state=tfm)
        self.assertEqual(result["counts"]["tfm_with_diary"], 4)
        self.assertEqual(result["counts"]["paper_with_diary"], 0)
        self.assertEqual(result["counts"]["historical_pending"], 15)
        self.assertIn("TimesFM 2.5", markdown(result))
        lstm = next(row for row in result["tracks"] if row["id"] == "tfm_lstm_2023")
        self.assertEqual((lstm["group"], lstm["return_pct"]), ("tfm_demo_adaptado", .25))
        self.assertIn("versión corregida 2026", lstm["label"])
        tfm["config_hash"] = "invalid"
        with self.assertRaisesRegex(ValueError, "otra configuración"):
            build(self.registry, self.config, now=self.now,
                  tfm_config=tfm_config, tfm_state=tfm)


    def test_weekly_ml_adaptation_uses_separate_usd_ledger(self):
        weekly_config = {"models": ["lgbm_return", "lgbm_direction", "lgbm_ranker",
                                     "mlp_return", "lstm_return", "arima_return",
                                     "ensemble_consensus"],
                         "currency": "USD", "paper_policy": {"capital": 100000.0}}
        keys = list(self.registry["weekly_ml_tracks"])
        weekly = {"config_hash": _config_hash(weekly_config), "first_session": "2026-10-02",
                  "last_session": "2026-10-09", "strategies": {
                      key: {"nav": 101000.0,
                            "pending": [],
                            "equity": [{"date": "2026-10-02", "nav": 100000.0},
                                       {"date": "2026-10-09", "nav": 101000.0}]}
                      for key in keys}}
        weekly["strategies"]["ensemble_consensus"]["pending"] = [
            {"ticker": "AMD"}, {"ticker": "INTC"}
        ]
        result = build(self.registry, self.config, now=self.now,
                       weekly_config=weekly_config, weekly_state=weekly)
        self.assertEqual(result["counts"]["weekly_ml_with_diary"], 0)
        self.assertEqual(result["counts"]["weekly_ml_legacy_with_ledger"], 9)
        ensemble = next(row for row in result["tracks"] if row["id"] == "weekly_ml_ensemble_2026")
        self.assertEqual(ensemble["group"], "weekly_ml_demo")
        self.assertTrue(ensemble["daily_mode"])
        self.assertEqual(ensemble["status"], "programada_sin_diario")
        self.assertIsNone(ensemble["return_pct"])
        self.assertIsNone(ensemble["last_session"])
        self.assertEqual(ensemble["equity_history"], [])
        old = next(row for row in result["tracks"] if row["id"] == "weekly_legacy_weekly_ml_ensemble_2026")
        self.assertEqual(old["group"], "weekly_ml_legacy")
        self.assertEqual(old["status"], "weekly_settled_demo")
        self.assertEqual(old["return_pct"], 1.0)
        self.assertIsNone(old["day_return_pct"])
        self.assertEqual(old["currency"], "USD")
        self.assertEqual(old["equity_history"][-1], {"date": "2026-10-09", "nav": 101000.0})
        self.assertEqual(old["activity_state"], "unknown")
        self.assertEqual(old["activity_label"], "Archivo · liquidación diferida retirada")
        self.assertEqual(old["pending_orders_count"], 0)
        self.assertEqual(old["archived_pending_orders_count"], 2)
        self.assertIn("NO participa en la competición diaria", old["note"])
        self.assertEqual(old["activity_tickers"], [])
        self.assertEqual(len(set(row["id"] for row in result["tracks"])), len(result["tracks"]))


    def test_weekly_daily_ledger_overrides_legacy_settlement_without_double_counting(self):
        config = {"models": ["lgbm_return", "lgbm_direction", "lgbm_ranker",
                             "mlp_return", "lstm_return", "arima_return",
                             "ensemble_consensus"],
                  "currency": "USD", "paper_policy": {"capital": 100000},
                  "universe_file": "weekly_ml/universe_sp500_2026-09-29.csv"}
        keys = list(self.registry["weekly_ml_tracks"])
        legacy = {"config_hash": _config_hash(config), "first_session": "2026-10-02",
                  "last_session": "2026-10-09", "strategies": {
                      key: {"nav": 105000.0, "pending": [],
                            "equity": [{"date": "2026-10-02", "nav": 100000},
                                       {"date": "2026-10-09", "nav": 105000}]}
                      for key in keys}}
        daily = {"config_hash": _config_hash(config),
                 "engine": "weekly_ml_daily_next_open_v1",
                 "first_session": "2026-10-09", "last_session": "2026-10-12",
                 "strategies": {
                     key: {"nav": 100100.0, "positions": {"AAA": {"shares": 2}},
                           "pending": [], "equity": [
                               {"date": "2026-10-09", "nav": 100000},
                               {"date": "2026-10-12", "nav": 100100}]}
                     for key in keys}}
        result = build(self.registry, self.config, now=self.now,
                       weekly_config=config, weekly_state=legacy, weekly_daily_state=daily)
        row = next(x for x in result["tracks"] if x["id"] == "weekly_ml_ensemble_2026")
        self.assertEqual(row["last_session"], "2026-10-12")
        self.assertEqual(row["return_pct"], 0.1)
        self.assertTrue(row["daily_mode"])
        self.assertEqual(row["activity_state"], "active")
        self.assertEqual(row["activity_tickers"], ["AAA"])
        self.assertEqual(row["equity_history"][-1]["date"], "2026-10-12")
        self.assertEqual(result["counts"]["weekly_ml_with_diary"], 9)
        self.assertEqual(result["counts"]["weekly_ml_legacy_with_ledger"], 9)
        old = next(x for x in result["tracks"] if x["id"] == "weekly_legacy_weekly_ml_ensemble_2026")
        self.assertEqual(old["group"], "weekly_ml_legacy")
        self.assertEqual(old["last_session"], "2026-10-09")
        self.assertEqual(old["return_pct"], 5.0)
        self.assertIsNone(old["day_return_pct"])
        self.assertEqual(old["last_equity"], 105000)
        self.assertEqual(row["last_equity"], 100100)
        self.assertNotEqual(row["initial_capital"], None)
        self.assertEqual(row["first_session"], "2026-10-09")

        book = daily["strategies"]["ensemble_consensus"]
        book["equity"].pop()
        book["paused_missing_quotes"] = {"date": "2026-10-12", "missing_tickers": ["AAA"]}
        result = build(self.registry, self.config, now=self.now,
                       weekly_config=config, weekly_state=legacy, weekly_daily_state=daily)
        blocked = next(x for x in result["tracks"] if x["id"] == "weekly_ml_ensemble_2026")
        healthy = next(x for x in result["tracks"] if x["id"] == "weekly_ml_benchmark_spy")
        self.assertEqual(blocked["last_session"], "2026-10-09")
        self.assertIsNone(blocked["day_return_pct"])
        self.assertIn("AAA", blocked["activity_label"])
        self.assertFalse(blocked["comparison_eligible"])
        self.assertIn("Valoración pausada", blocked["comparison_exclusion_reason"])
        self.assertEqual(healthy["last_session"], "2026-10-12")
        self.assertTrue(healthy["comparison_eligible"])

    def test_one_weekly_mark_never_counts_as_a_settled_return(self):
        config = {"models": ["lgbm_return", "lgbm_direction", "lgbm_ranker",
                             "mlp_return", "lstm_return", "arima_return", "ensemble_consensus"],
                  "currency": "USD", "paper_policy": {"capital": 100000.0}}
        keys = list(self.registry["weekly_ml_tracks"])
        book = {"config_hash": _config_hash(config), "first_session": "2026-10-02",
                "last_session": "2026-10-02", "strategies": {
                    key: {"nav": 100000.0, "pending": [{"ticker": "AAA"}],
                          "equity": [{"date": "2026-10-02", "nav": 100000.0}]}
                    for key in keys}}
        result = build(self.registry, self.config, now=self.now,
                       weekly_config=config, weekly_state=book)
        legacy = [x for x in result["tracks"] if x["group"] == "weekly_ml_legacy"]
        forward = [x for x in result["tracks"] if x["group"] == "weekly_ml_demo"]
        self.assertEqual(len(legacy), len(forward))
        self.assertEqual(len(legacy), 9)
        self.assertTrue(all(x["return_pct"] is None and
                            x["status"] == "weekly_awaiting_first_settlement" for x in legacy))
        self.assertTrue(all(x["return_pct"] is None and not x["equity_history"]
                            for x in forward))

    def test_tfg_corrected_uses_separate_weekly_ledger(self):
        tfg_config = {
            "name": "TFG_2021_corrected_2026",
            "currency": "USD",
            "portfolio": {"capital": 100000.0}
        }
        tfg = {
            "config_hash": _config_hash(tfg_config),
            "first_signal_session": "2026-10-02",
            "last_signal_session": "2026-10-09",
            "nav": 101500.0,
            "equity": [
                {"date": "2026-10-02", "nav": 100000.0},
                {"date": "2026-10-09", "nav": 101500.0}
            ]
        }
        result = build(self.registry, self.config, now=self.now,
                       tfg_config=tfg_config, tfg_state=tfg)
        self.assertEqual(result["counts"]["tfg_with_diary"], 1)
        row = next(x for x in result["tracks"] if x["id"] == "tfg_corrected_2026")
        self.assertEqual(row["group"], "tfg_demo_adaptado")
        self.assertEqual(row["return_pct"], 1.5)
        self.assertEqual(row["day_return_pct"], 1.5)
        self.assertEqual(row["currency"], "USD")
        self.assertEqual(row["equity_history"][-1], {"date": "2026-10-09", "nav": 101500.0})
        self.assertIn("TFG corregido 2026", markdown(result))


    def test_buy_the_dip_uses_separate_monthly_ledger_and_risk(self):
        btd_config = {
            "name": "MIDAS_buy_the_dip_corpus_v0_2026",
            "currency": "USD",
            "paper_policy": {"capital": 100000.0},
        }
        btd = {
            "config_hash": _config_hash(btd_config),
            "strategy_id": "buy_the_dip_corpus_2026_v0",
            "first_session": "2026-10-01",
            "last_session": "2026-10-05",
            "nav": 99000.0,
            "equity": [
                {"date": "2026-10-01", "nav": 100000.0},
                {"date": "2026-10-02", "nav": 102000.0},
                {"date": "2026-10-05", "nav": 99000.0},
            ],
        }
        result = build(self.registry, self.config, now=self.now,
                       btd_config=btd_config, btd_state=btd)
        self.assertEqual(result["counts"]["buy_the_dip_with_diary"], 1)
        row = next(x for x in result["tracks"] if x["id"] == "buy_the_dip_corpus_2026_v0")
        self.assertEqual(row["group"], "buy_the_dip_demo")
        self.assertEqual(row["return_pct"], -1.0)
        self.assertEqual(row["risk_observations"], 3)
        self.assertIsNone(row["annualized_volatility_pct"])
        self.assertAlmostEqual(row["max_drawdown_pct"], -2.941176, places=5)
        self.assertIsNone(row["sharpe_0rf"])
        self.assertIn("Buy The Dip", markdown(result))


    def test_risk_volatility_and_sharpe_wait_for_enough_observations(self):
        btd_config = {
            "name": "MIDAS_buy_the_dip_corpus_v0_2026",
            "currency": "USD",
            "paper_policy": {"capital": 100000.0},
        }
        equity = []
        nav = 100000.0
        for day in range(1, 12):
            nav *= 1.002 if day % 2 else 0.999
            equity.append({"date": f"2026-10-{day:02d}", "nav": nav})
        btd = {
            "config_hash": _config_hash(btd_config),
            "strategy_id": "buy_the_dip_corpus_2026_v0",
            "first_session": equity[0]["date"],
            "last_session": equity[-1]["date"],
            "nav": equity[-1]["nav"],
            "equity": equity,
        }
        result = build(self.registry, self.config, now=self.now,
                       btd_config=btd_config, btd_state=btd)
        row = next(x for x in result["tracks"] if x["id"] == "buy_the_dip_corpus_2026_v0")
        self.assertEqual(row["risk_observations"], 11)
        self.assertIsNotNone(row["annualized_volatility_pct"])
        self.assertIsNotNone(row["sharpe_0rf"])


    def test_capital_cycle_uses_separate_monthly_ledger(self):
        capital_config = {
            "name": "MIDAS_capital_cycle_inflection_2026",
            "currency": "USD",
            "paper_policy": {"capital": 100000.0},
        }
        capital = {
            "config_hash": _config_hash(capital_config),
            "strategy_id": "capital_cycle_inflection_2026",
            "first_session": "2026-09-30",
            "last_session": "2026-10-01",
            "nav": 101250.0,
            "equity": [
                {"date": "2026-09-30", "nav": 100000.0},
                {"date": "2026-10-01", "nav": 101250.0},
            ],
            "positions": {"OXY": {}, "QCOM": {}},
            "pending": None,
        }
        result = build(self.registry, self.config, now=self.now,
                       capital_config=capital_config, capital_state=capital)
        self.assertEqual(result["counts"]["capital_cycle_with_diary"], 1)
        row = next(x for x in result["tracks"] if x["id"] == "capital_cycle_inflection_2026")
        self.assertEqual(row["group"], "capital_cycle_demo")
        self.assertEqual(row["return_pct"], 1.25)
        self.assertEqual(row["day_return_pct"], 1.25)
        self.assertEqual(row["currency"], "USD")
        self.assertEqual(row["activity_label"], "2 posiciones abiertas")
        self.assertEqual(row["activity_tickers"], ["OXY", "QCOM"])
        self.assertIn("underinvestment", row["note"])



    def test_shared_sp500_campaign_policy_excludes_8_stock_and_ibex_ledgers(self):
        weekly = {"universe_file": "weekly_ml/universe_sp500_2026-09-29.csv",
                  "models": ["lgbm_return", "lgbm_direction", "lgbm_ranker",
                             "mlp_return", "lstm_return", "arima_return",
                             "ensemble_consensus"], "paper_policy": {"capital": 100000}}
        daily = {"name": "MIDAS_timesfm_2p5_eur_daily_2026",
                 "currency": "EUR", "initial_capital": 100000,
                 "universe_file": "weekly_ml/universe_sp500_2026-09-29.csv"}
        out = build(self.registry, self.config, now=self.now,
                    weekly_config=weekly, timesfm_daily_config=daily)
        paper = next(x for x in out["tracks"] if x["id"] == "ema_rsi_fixed")
        self.assertFalse(paper["comparison_eligible"])
        self.assertIn("8 activos", paper["comparison_exclusion_reason"])
        tfm = next(x for x in out["tracks"] if x["id"] == "tfm_arima_2023")
        self.assertFalse(tfm["comparison_eligible"])
        day = next(x for x in out["tracks"] if x["id"] == "timesfm_2p5_daily_eur_paper")
        self.assertTrue(day["comparison_eligible"])
        self.assertEqual(day["comparison_universe_symbols"], 503)
        self.assertIsNone(day["return_pct"])
        weekly_model = next(x for x in out["tracks"] if x["id"] == "weekly_ml_arima_2026")
        self.assertTrue(weekly_model["comparison_eligible"])

    def test_small_universe_is_not_comparable_by_naming(self):
        config = {"name": "MIDAS_timesfm_2p5_eur_daily_2026",
                  "currency": "EUR", "initial_capital": 100000,
                  "universe_file": "only_eight_stocks.csv"}
        out = build(self.registry, self.config, now=self.now, timesfm_daily_config=config)
        row = next(x for x in out["tracks"] if x["id"] == "timesfm_2p5_daily_eur_paper")
        self.assertFalse(row["comparison_eligible"])
        self.assertIsNone(row["return_pct"])


    def test_classic_sp500_is_a_new_comparable_campaign_without_legacy_backfill(self):
        conf = {"name": "MIDAS_classic_SP500_forward_2026",
                "universe_file": "weekly_ml/universe_sp500_2026-09-29.csv",
                "initial_capital": 100000,
                "strategies": {name: {} for name in self.registry["classic_sp500_tracks"] if name != "benchmark_spy"}}
        out = build(self.registry, self.config, now=self.now, classic_sp500_config=conf)
        old = next(row for row in out["tracks"] if row["id"] == "ema_rsi_fixed")
        new = next(row for row in out["tracks"] if row["id"] == "classic_sp500_ema_rsi_fixed")
        self.assertFalse(old["comparison_eligible"])
        old_spy = next(row for row in out["tracks"] if row["id"] == "benchmark_spy")
        self.assertFalse(old_spy["comparison_eligible"])
        self.assertIsNone(old_spy["comparison_universe_id"])
        new_spy = next(row for row in out["tracks"] if row["id"] == "classic_sp500_benchmark_spy")
        self.assertTrue(new_spy["comparison_eligible"])
        self.assertEqual(new_spy["comparison_universe_symbols"], 503)
        self.assertTrue(new["comparison_eligible"])
        self.assertEqual(new["comparison_universe_symbols"], 503)
        self.assertIsNone(new["return_pct"])
        self.assertIsNone(new["first_session"])
        self.assertEqual(new["status"], "programada_sin_diario")
        self.assertNotEqual(old["id"], new["id"])

    def test_merger_receivable_is_disclosed_and_excluded_from_certified_comparison(self):
        conf = {"name": "MIDAS_classic_SP500_forward_2026",
                "universe_file": "weekly_ml/universe_sp500_2026-09-29.csv", "initial_capital": 100000,
                "strategies": {n: {} for n in self.registry["classic_sp500_tracks"] if n != "benchmark_spy"}}
        state = {"config_hash": _config_hash(conf), "engine": "classic_sp500_next_open_v2",
                 "first_session": "2026-10-30", "last_session": "2026-11-02", "books": {
                     name: {"nav": 100001., "positions": {}, "pending": {}, "equity": [
                         {"date": "2026-10-30", "nav": 100000.},
                         {"date": "2026-11-02", "nav": 100001.}]}
                     for name in self.registry["classic_sp500_tracks"]}}
        state["books"]["genetic_frozen"]["equity"][-1]["provisional_corporate_valuation"] = True
        state["books"]["genetic_frozen"]["equity"][-1]["unsettled_receivables"] = ["AES_CASH_2026-12-02"]
        state["books"]["genetic_frozen"]["outage_control"] = {"first_trading_session": "2026-11-04"}
        paused = state["books"]["buy_hold_equal_weight"]
        paused["equity"].pop()
        paused["paused_missing_quotes"] = {"last_valued_session": "2026-10-30", "missing_tickers": ["AES"]}
        out = build(self.registry, self.config, now=self.now,
                    classic_sp500_config=conf, classic_sp500_state=state)
        row = next(r for r in out["tracks"] if r["id"] == "classic_sp500_genetic_frozen")
        self.assertFalse(row["comparison_eligible"])
        self.assertIn("VALORACIÓN PROVISIONAL", row["activity_label"])
        self.assertIn("2026-11-04", row["activity_label"])
        self.assertIn("provisional", row["comparison_exclusion_reason"])
        self.assertIn("canje en efectivo", row["note"])
        self.assertNotIn("OCC", row["note"])
        paused_row = next(r for r in out["tracks"] if r["id"] == "classic_sp500_buy_hold_equal_weight")
        self.assertFalse(paused_row["comparison_eligible"])
        self.assertIn("Valoración pausada", paused_row["comparison_exclusion_reason"])
        unaffected = next(r for r in out["tracks"] if r["id"] == "classic_sp500_benchmark_spy")
        self.assertTrue(unaffected["comparison_eligible"])
        incident = {"schema": "midas.source_quarantine.v1", "status": "open",
                    "sessions": [{"session": "2026-11-02"}]}
        quarantined = build(self.registry, self.config, now=self.now,
                            classic_sp500_config=conf, classic_sp500_state=state,
                            source_quarantine=incident)
        benchmark = next(r for r in quarantined["tracks"] if r["id"] == "classic_sp500_benchmark_spy")
        self.assertFalse(benchmark["comparison_eligible"])
        self.assertEqual(benchmark["source_quarantine_sessions"], ["2026-11-02"])
        self.assertIn("pendiente de revisión", benchmark["comparison_exclusion_reason"])
        incident["status"] = "resolved"
        with self.assertRaisesRegex(ValueError, "quarantine"):
            build(self.registry, self.config, now=self.now,
                  classic_sp500_config=conf, classic_sp500_state=state,
                  source_quarantine=incident)

    def test_classic_late_reconciliation_is_public_and_mixed_orders_are_not_all_buys(self):
        conf = {"name": "MIDAS_classic_SP500_forward_2026",
                "universe_file": "weekly_ml/universe_sp500_2026-09-29.csv",
                "initial_capital": 100000,
                "strategies": {name: {} for name in self.registry["classic_sp500_tracks"] if name != "benchmark_spy"}}
        state = {"config_hash": _config_hash(conf), "engine": "classic_sp500_next_open_v2",
                 "first_session": "2026-10-30", "last_session": "2026-11-02", "books": {
                     name: {"nav": 100001., "positions": {}, "pending": {}, "equity": [
                         {"date": "2026-10-30", "nav": 100000.},
                         {"date": "2026-11-02", "nav": 100001.}]}
                     for name in self.registry["classic_sp500_tracks"]}}
        book = state["books"]["macd_12_26_9"]
        book["equity"][-1]["late_recorded_verified_date"] = True
        book["pending"] = {"AAA": {"side": "buy"}, "BBB": {"side": "sell"}}
        before = copy.deepcopy(state)
        out = build(self.registry, self.config, now=self.now,
                    classic_sp500_config=conf, classic_sp500_state=state)
        row = next(r for r in out["tracks"] if r["id"] == "classic_sp500_macd_12_26_9")
        self.assertIn("2 órdenes paper", row["activity_label"])
        self.assertNotIn("compras", row["activity_label"])
        self.assertIn("Cálculo tardío: 2026-11-02", row["activity_label"])
        self.assertIn("no acredita una ejecución puntual", row["note"])
        self.assertEqual(row["late_calculation_sessions"], ["2026-11-02"])
        self.assertEqual(state, before)
        self.assertEqual(row["last_equity"], 100001.)


    def test_unobserved_weekly_close_after_cutover_disclosed_and_excluded(self):
        models = ["lgbm_return", "lgbm_direction", "lgbm_ranker",
                  "mlp_return", "lstm_return", "arima_return", "ensemble_consensus"]
        config = {
            "models": models, "currency": "USD",
            "paper_policy": {"capital": 100000.0},
            "universe_file": "weekly_ml/universe_sp500_2026-09-29.csv",
        }
        keys = list(self.registry["weekly_ml_tracks"])
        state = {
            "config_hash": _config_hash(config),
            "engine": "weekly_ml_daily_next_open_v1",
            "first_session": "2026-10-09",
            "last_session": "2026-11-16",
            "strategies": {
                key: {
                    "nav": 100000.0, "cash": 100000.0, "positions": {},
                    "pending": [], "events": [], "trades": [],
                    "equity": [{"date": "2026-10-09", "nav": 100000.0},
                               {"date": "2026-11-16", "nav": 100000.0}],
                }
                for key in keys
            },
        }
        # Pre-cutover weekly simulations are part of the original historical
        # contract; only unobserved prospective-era exits contaminate the
        # certified comparison.
        state["strategies"]["lgbm_direction"]["events"] = [
            {"date": "2026-11-06", "type": "sell",
             "execution": "simulated_week_close", "ticker": "AAA"},
            {"date": "2026-11-13", "type": "sell",
             "execution": "simulated_week_close", "ticker": "BBB"},
            {"date": "2026-11-13", "type": "sell",
             "execution": "simulated_week_close", "ticker": "CCC"},
        ]
        original = copy.deepcopy(state)
        out = build(self.registry, self.config, now=self.now,
                    weekly_config=config, weekly_daily_state=state)
        contaminated = next(row for row in out["tracks"]
                            if row["id"] == "weekly_ml_lgbm_direction_2026")
        intact = next(row for row in out["tracks"]
                      if row["id"] == "weekly_ml_lgbm_ranker_2026")
        self.assertEqual(contaminated["execution_quality_status"],
                         "unobserved_post_cutover_weekly_sales")
        self.assertEqual(contaminated["unobserved_weekly_sales_count"], 2)
        self.assertEqual(contaminated["unobserved_weekly_sales_sessions"],
                         ["2026-11-13"])
        self.assertEqual(contaminated["data_quality_status"],
                         "unobserved_weekly_sales_in_nav")
        self.assertFalse(contaminated["comparison_eligible"])
        self.assertIn("sin cotización intradía observada",
                      contaminated["note"])
        self.assertIn("simulación", contaminated["comparison_exclusion_reason"])
        self.assertEqual(contaminated["last_equity"], 100000.0)
        self.assertEqual(contaminated["return_pct"], 0.0)
        self.assertTrue(intact["comparison_eligible"])
        self.assertNotIn("unobserved_weekly_sales_count", intact)
        self.assertEqual(state, original)


        # Approved contingency is reported separately, but is still not an
        # observed execution and does not qualify as certified performance.
        future = copy.deepcopy(state)
        future["last_session"] = "2026-12-11"
        for book in future["strategies"].values():
            book["equity"][-1]["date"] = "2026-12-11"
        future["strategies"]["lgbm_direction"]["events"].append({
            "date": "2026-12-11", "type": "sell", "ticker": "DDD",
            "execution": "simulated_week_close",
            "contingency": {"policy": "weekly_exit_contingency_v1",
                            "scheduled_session": "2026-12-11"}})
        future_before = copy.deepcopy(future)
        out = build(self.registry, self.config, now=self.now,
                    weekly_config=config, weekly_daily_state=future)
        row = next(r for r in out["tracks"] if r["id"] == "weekly_ml_lgbm_direction_2026")
        self.assertEqual(row["unobserved_weekly_sales_count"], 3)
        self.assertEqual(row["contingency_weekly_sales_count"], 1)
        self.assertEqual(row["contingency_weekly_sales_sessions"], ["2026-12-11"])
        self.assertFalse(row["comparison_eligible"])
        self.assertIn("Contingencia autorizada:", row["note"])
        self.assertEqual(future, future_before)


if __name__ == "__main__":
    unittest.main()
