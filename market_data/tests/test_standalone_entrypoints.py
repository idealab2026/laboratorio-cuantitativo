"""Exercise the strategy imports with standalone script paths, as in Actions."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class StandaloneSourceTest(unittest.TestCase):
    def test_weekly_and_tfg_can_import_shared_source_without_pythonpath(self):
        for directory in ("weekly_ml", "tfg_ahp"):
            with self.subTest(directory=directory):
                code = ("import sys; sys.path.insert(0, " + repr(str(ROOT / directory)) + "); "
                        "import data; data.eligible_session=lambda now: None; "
                        "assert data.live_panel({}, '') is None")
                result = subprocess.run([sys.executable, "-I", "-c", code],
                                        text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_timesfm_standalone_filters_suspended_symbols(self):
        code = ("import sys; sys.path.insert(0, " + repr(str(ROOT / "timesfm_strategy")) + "); "
                "import run; run.load_universe=lambda path: ['AES','TECH','AAPL','BK']; "
                "from unittest.mock import Mock; "
                "run._download=Mock(side_effect=lambda tickers,*a,**k: {t:t for t in tickers}); "
                "panel=run._market_frame({'universe_file':'x','benchmark':'SPY'}, "
                "'2026-12-04',signal=True); "
                "assert run._download.call_args.args[0]==['AAPL','BNY','SPY']; "
                "assert panel=={'AAPL':'AAPL','BK':'BNY','SPY':'SPY'}")
        result = subprocess.run([sys.executable, "-I", "-c", code],
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
