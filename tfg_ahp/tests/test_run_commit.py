"""A blocked forward book must not publish an unadmitted forecast."""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tfg_ahp"))
spec = importlib.util.spec_from_file_location("tfg_run_transaction_test", ROOT / "tfg_ahp/run.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class SignalPublicationTests(unittest.TestCase):
    def test_unreconciled_book_does_not_create_new_signal_file(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)
            config = path / "tfg_ahp/config.json"
            config.parent.mkdir()
            config.write_text(json.dumps({"schema_version": 1, "calendar": "XNYS",
                                          "universe_file": "universe.json", "version": "test"}))
            output = path / "state"
            with patch.object(runner, "live_panel", return_value=({}, {}, [], {}, "2026-12-04")), \
                 patch.object(runner, "is_week_end_session", return_value=True), \
                 patch.object(runner, "build_signal", return_value={"asof": "2026-12-04"}), \
                 patch.object(runner, "advance", side_effect=ValueError("open positions")):
                with self.assertRaisesRegex(ValueError, "open positions"):
                    runner.run(config, output)
            self.assertFalse((output / "signals/2026-12-04.json").exists())
            self.assertFalse((output / "ledger.json").exists())

    def test_admitted_signal_and_ledger_are_published(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)
            config = path / "tfg_ahp/config.json"
            config.parent.mkdir()
            config.write_text(json.dumps({"schema_version": 1, "calendar": "XNYS",
                                          "universe_file": "universe.json", "version": "test"}))
            output = path / "state"
            signal = {"asof": "2026-12-04", "status": "signal", "selections": []}
            state = {"nav": 100000., "currency": "USD", "equity": [{"nav": 100000.}]}
            with patch.object(runner, "live_panel", return_value=({}, {}, [], {}, "2026-12-04")), \
                 patch.object(runner, "is_week_end_session", return_value=True), \
                 patch.object(runner, "build_signal", return_value=signal), \
                 patch.object(runner, "advance", return_value=(state, True)):
                result = runner.run(config, output)
            self.assertEqual(result["status"], "signal_recorded")
            self.assertEqual(json.loads((output / "signals/2026-12-04.json").read_text())["asof"], "2026-12-04")
            self.assertEqual(json.loads((output / "ledger.json").read_text())["nav"], 100000.)


if __name__ == "__main__":
    unittest.main()
