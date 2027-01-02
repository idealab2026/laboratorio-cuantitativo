"""Shared raw Yahoo download fault isolation, deterministic/offline."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run


class SharedYahooBatchTests(unittest.TestCase):
    def test_forecast_download_uses_dated_aliases_but_returns_frozen_keys(self):
        aliases = {"BK": "BNY", "FI": "FISV", "MMC": "MRSH", "PSKY": "SKYD"}
        for filename in ("config.json", "config-daily.json"):
            config = run.read(run.ROOT / "timesfm_strategy" / filename)
            universe = run.load_universe(config["universe_file"])
            frames = {vendor: object() for vendor in [*aliases.values(), "SPY"]}
            with self.subTest(filename=filename), patch.object(
                    run, "_download", return_value=frames) as download:
                panel = run._market_frame(config, "2026-12-31", signal=True)
                requested, _, end = download.call_args.args
                self.assertEqual(end, "2027-01-01")
                self.assertEqual(len(universe), 503)
                self.assertNotIn("MKTX", requested)
                self.assertEqual(set(panel), {*aliases, "SPY"})
                self.assertIs(panel["SPY"], frames["SPY"])
                for symbol, vendor in aliases.items():
                    self.assertNotIn(symbol, requested)
                    self.assertEqual(requested.count(vendor), 1)
                    self.assertIs(panel[symbol], frames[vendor])

    def test_no_early_rename_or_fallback_to_stale_symbol(self):
        config = {"universe_file": "unused", "benchmark": "SPY"}
        with patch.object(run, "load_universe", return_value=["BK"]), patch.object(
                run, "_download", return_value={"BK": object()}) as download:
            self.assertIn("BK", run._market_frame(config, "2026-12-01", signal=True))
            self.assertIn("BK", download.call_args.args[0])
            self.assertNotIn("BK", run._market_frame(config, "2026-12-02", signal=True))
            self.assertIn("BNY", download.call_args.args[0])

    def test_alias_collision_fails_before_download(self):
        config = {"universe_file": "unused", "benchmark": "SPY"}
        with patch.object(run, "load_universe", return_value=["BK", "BNY"]), patch.object(
                run, "_download") as download:
            with self.assertRaisesRegex(ValueError, "Duplicate provider symbol"):
                run._market_frame(config, "2026-12-31", signal=True)
            download.assert_not_called()

    def test_one_bad_symbol_does_not_drop_rest_of_forty(self):
        symbols = ["BAD"] + [f"S{i:03}" for i in range(39)]
        calls = []

        def download(batch, **kwargs):
            calls.append(tuple(batch))
            if "BAD" in batch and len(batch) > 1:
                raise ConnectionError("one symbol poisoned vendor batch")
            return {ticker: object() for ticker in batch if ticker != "BAD"}

        with patch.dict(sys.modules, {"yfinance": SimpleNamespace(download=download)}):
            with patch.object(run, "_series", side_effect=lambda raw, ticker: raw[ticker]):
                observed = run._download(symbols, "2026-10-01", "2026-10-27",
                                         allow_missing=True)
        self.assertEqual(set(observed), set(symbols) - {"BAD"})
        self.assertGreater(len(calls), 1)
        self.assertLessEqual(len(calls), 1 + 24)
        # The failed ticker has no synthetic price, even after retry.
        self.assertNotIn("BAD", observed)

    def test_vendor_outage_is_bounded_and_does_not_invent_frames(self):
        symbols = [f"S{i:03}" for i in range(503)]
        calls = []

        def outage(batch, **kwargs):
            calls.append(tuple(batch))
            raise ConnectionError("vendor unavailable")

        with patch.dict(sys.modules, {"yfinance": SimpleNamespace(download=outage)}):
            observed = run._download(symbols, "2026-10-01", "2026-10-27",
                                     allow_missing=True)
        self.assertEqual(observed, {})
        # Thirteen 40-symbol batches plus at most twenty-four retries.
        self.assertLessEqual(len(calls), 13 + 24)
        self.assertEqual(len(set(symbols)), 503)

    def test_strict_mode_still_fails_closed(self):
        calls = []

        def outage(batch, **kwargs):
            calls.append(tuple(batch))
            raise ConnectionError("do not misstate mandatory marks")

        with patch.dict(sys.modules, {"yfinance": SimpleNamespace(download=outage)}):
            with self.assertRaises(ConnectionError):
                run._download(["AAPL", "SPY"], "2026-10-01", "2026-10-27",
                              allow_missing=False)
        self.assertEqual(len(calls), 1)

    def test_partial_vendor_response_retains_good_symbols(self):
        with patch.dict(sys.modules, {"yfinance": SimpleNamespace(
            download=lambda batch, **kwargs: {"AAPL": object()}
        )}):
            with patch.object(run, "_series", side_effect=lambda raw, ticker: raw[ticker]):
                frames = run._download(["AAPL", "BAD"], "2026-10-01",
                                       "2026-10-27", allow_missing=True)
        self.assertEqual(set(frames), {"AAPL"})


if __name__ == "__main__":
    unittest.main()
