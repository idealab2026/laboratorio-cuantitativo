"""Regression tests at the actual MIDAS article boundary, including the inverse G05 check."""
import copy
import json
from pathlib import Path
import subprocess
import unittest

from audit_hims_complete_release import EDITION, PRINT_REVIEW
from audit_thesis_standard import load_thesis_framework
from build_thesis_pdfs import standalone_html, reader_print_html
from thesis_contract import (inspect_hims, compare, hims_bindings, validate_frame, audit_destinations,
                             verify_publication, verify_market_bridge, Tree)

ROOT=Path(__file__).resolve().parents[1]


class Structure(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.f=load_thesis_framework()
        master=(ROOT/EDITION/"index.html").read_text(encoding="utf-8")
        cls.web=standalone_html(ROOT,master)
        cls.pdf=reader_print_html(ROOT,master)
        cls.record=hims_bindings(ROOT)["sections"]
        cls.printed=json.loads((ROOT/PRINT_REVIEW).read_text(encoding="utf-8"))

    def test_artifacts_match_independently(self):
        slots=verify_publication(ROOT,self.f,self.web,self.pdf,self.printed)
        self.assertEqual(len(slots),202)
        self.assertEqual(sum(len(s["equations"])for s in self.record.values()),98)
        self.assertEqual(len(self.printed["contract"]["pages"]),389)
        self.assertEqual(len(self.f["parts"]),88)
        self.assertEqual(len(self.f["plan"]),99)
        self.assertEqual([x for x in self.f["parts"] if x.rsplit(".",1)[0]=="9.10"],
                         ["9.10."+str(i) for i in range(1,8)])
        self.assertEqual(len(self.record["9.10"]["items"]),12)
        self.assertNotIn("205,072965",self.web)
        self.assertIn("204,791986",self.web)
        self.assertIn("62,72 USD",self.web)
        self.assertIn("32,81 %",self.web)

    def test_handbook_and_step_maps_are_generated(self):
        subprocess.run(["node","scripts/sync_thesis_framework.mjs"],cwd=ROOT,check=True)

    def test_reusable_pending_template(self):
        from thesis_contract import positions
        obj=json.loads(subprocess.check_output(["node","scripts/sync_thesis_framework.mjs","--skeleton"],cwd=ROOT))
        self.assertEqual([(n["key"],n["at"])for n in obj["slots"]],list(positions(self.f)))
        self.assertTrue(all(node["status"]=="pending" and len(node["responsibility"]["create"])==1
                            for node in obj["slots"]))

    def test_fraction_requires_numerator_and_denominator(self):
        from thesis_contract import verify_equations
        for channel in (self.web,self.pdf):
            tree=Tree(channel).root
            verify_equations(tree)
            self.assertEqual(len(list(tree.all("mfrac"))),49)
        with self.assertRaisesRegex(ValueError,"mfrac"):
            verify_equations(Tree('<math><mfrac><mtext>ab</mtext></mfrac>'
                                  '<annotation encoding="application/x-tex">a/b</annotation></math>').root)

    def test_inverse_missing_and_duplicate(self):
        for before,after in [
            ('id="sub-9-10-6"','id="sub-9-10-5"'),
            ('data-mc-slot="table:ronic_test"','data-mc-slot="table:alien"'),
            ('<section id="sub-7-1">','<section id="sub-7-1"><table><tr><th>Extra</th></tr></table>'),
            ('</header>','</header><figure><svg></svg></figure>'),
            ('<section id="sub-8-3">','<section id="sub-8-3"><h4>Otra tesis</h4>'),
            ('<section id="sub-9-5">','<section id="sub-9-5"><math>1+1</math>'),
            ('62,72 USD','62,82 USD'),
            ('id="sub-2-2"','id="sub-2-1"'),
            ('data-mc-check="9.4.6"','data-mc-check="9.4.7"'),
            ('<th>Indicador</th>','<th>Periodo incorrecto</th>'),
        ]:
            with self.subTest(before=before):
                changed=self.web.replace(before,after)
                self.assertNotEqual(len(changed.split(after)),len(self.web.split(after)))
                with self.assertRaises(ValueError):
                    compare(inspect_hims(changed,self.f,True)[0],self.record)

    def test_reporting_column_and_visual_series_change(self):
        tree=Tree(self.web).root
        for tag in ("table","figure","math"):
            subject=next(x for x in tree.all(tag) if not x.inside("print-panels"))
            for payload in ("",subject.raw*2,subject.raw.replace(subject.inner,"TRUNCATED")):
                with self.assertRaises((ValueError, StopIteration)):
                    compare(inspect_hims(self.web[:subject.start]+payload+self.web[subject.end:],self.f,True)[0],
                            self.record)

    def test_order_and_unregistered_part_fail(self):
        for altered in ("part:9.10.8","table:unauthorized","chart:valuation_sensitivity"):
            f=copy.deepcopy(self.f)
            f["plan"]["9.10"].append(altered)
            with self.assertRaises(ValueError):
                validate_frame(f)

    def test_no_numeric_drift_in_gap(self):
        with self.assertRaises(ValueError):
            verify_market_bridge(ROOT,self.web.replace("742,4 pp","700,0 pp"))

    def test_pdf_location_cannot_be_a_placeholder(self):
        real=self.printed["contract"]["pages"]
        for page in [0,len(real)+20,2]:
            with self.assertRaises(ValueError):
                audit_destinations(self.f,self.record,{**real,"sub-9-10-7":page},self.printed["pdf"]["pages"])


if __name__=="__main__":
    unittest.main()
