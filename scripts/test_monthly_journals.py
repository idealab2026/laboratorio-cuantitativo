import json
import tempfile
import unittest
from pathlib import Path

from monthly_journals import monthly_sources


class MonthlyJournalTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.day = "2027-01-29"
        self.decision = {"signal_date": self.day, "sectors": {}, "selected": []}
        self.review = dict(config_hash="cfg", decision_session=self.day, eligible_count=0,
                           note="", rows=[], schema_version=1, scored_count=0,
                           selected_count=0, universe_count=0, universe_hash="u")
        for engine in ("buy_the_dip_state", "capital_cycle_state"):
            self.write(engine, "ledger.json", {"signals": [{"date": self.day, "selected": []}],
                                               "universe_hash": "u"})
            self.write(engine, f"signals/{self.day}.json", self.decision)
            self.write(engine, f"universe_reviews/{self.day}.json", self.review)

    def write(self, engine, name, data):
        path = self.root / engine / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_only_three_source_paths_for_a_new_month(self):
        for extra in ("signals/2027-02-26.json", "signals/extra.json",
                      "signals/nested/2027-01-29.json"):
            self.write("capital_cycle_state", extra, self.decision)
        self.assertEqual(set(monthly_sources(self.root)), {
            "capital_cycle_state/signals/2027-01-29.json",
            "buy_the_dip_state/signals/2027-01-29.json",
            "buy_the_dip_state/universe_reviews/2027-01-29.json",
        })

    def test_mismatched_review_and_signal_are_not_admitted(self):
        self.write("buy_the_dip_state", f"universe_reviews/{self.day}.json",
                   dict(self.review, decision_session="2027-02-26"))
        self.write("capital_cycle_state", f"signals/{self.day}.json",
                   dict(self.decision, selected=["OTHER"]))
        self.assertEqual(list(monthly_sources(self.root)), ["buy_the_dip_state/signals/2027-01-29.json"])

    def test_broken_or_linked_signal_does_not_authorize_a_review(self):
        p = self.root / "capital_cycle_state" / "signals" / f"{self.day}.json"
        p.write_text("{", encoding="utf-8")
        q = self.root / "buy_the_dip_state" / "signals" / p.name
        q.rename(q.with_suffix(".backup"))
        q.symlink_to(q.with_suffix(".backup"))
        self.assertEqual(list(monthly_sources(self.root)), [])
