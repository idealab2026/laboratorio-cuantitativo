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




class FigureReadback(unittest.TestCase):
    """The layout and reader must agree even when a table spans a folio."""
    frame = {"version":"v1", "sections":[["summary","Resumen"]],
             "subsections":{"summary":["Ejemplo"]}, "plan":{"1.1":["chart:result","table:values"]}}
    markup = (
        '<h3 data-mc-key="main:1.1" id="a">1.1. Ejemplo</h3>'
        '<figure data-mc-key="chart:result" id="b"><h4>Ingresos</h4>'
        '<div class="figure-panel"><svg><title>Metadato</title><path><title>Flujo</title></path>'
        '<text>15,40 %</text></svg></div><figcaption>Fuente</figcaption></figure>'
        '<div class="data-block"><div class="caption">Importes</div><div class="table-wrap">'
        '<table data-mc-key="table:values" id="c"><thead><tr><th>Año</th><th>Valor</th></tr></thead>'
        '<tbody><tr><td>2025</td><td>25</td></tr><tr><td>2026</td><td>26</td></tr></tbody></table></div></div>')
    raw = ("1.1. Ejemplo\nIngresos\n15,40 %\nFuente\nAño Valor\n2025 25\nImportes"
           "\n@IdeaLabES\n@IdeaLabES\n@IdeaLabES\n@IdeaLabES\fIDEA LAB MIDAS / EX\n"
           "MIDAS · 2 / 2 @IdeaLabES\nAño Valor\n2026 26\f")

    def read(self, markup=None, raw=None, mutate=None):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from thesis_contract import print_inventory, verified_extraction
        with TemporaryDirectory() as folder, patch("subprocess.check_output", return_value=raw or self.raw):
            web, pdf = Path(folder)/"index.html", Path(folder)/"proof.pdf"
            web.write_text(markup or self.markup, encoding="utf-8")
            pdf.write_bytes(b"fixture")
            rendered = print_inventory("EX", self.frame, web, pdf)
            if mutate:
                mutate(rendered["pdf"]["elements"])
            gate = {"reviewer":"test", "reviewed_at":"2026-12-20"}
            verified_extraction("EX", self.frame, {"rendered":rendered}, gate, web, pdf)
            return rendered["pdf"]["elements"]

    def test_title_svg_metadata_and_exact_continuation_header(self):
        items = self.read()
        self.assertEqual(items[1]["text"], "Ingresos 15,40 % Fuente")
        self.assertEqual([x["page"] for x in items], [1,1,1])

    def test_undeclared_content_still_fails(self):
        for extra in ("<h4>Otro</h4>", "<h5>Otro</h5>", "<table></table>", "<figure></figure>"):
            with self.subTest(extra=extra), self.assertRaisesRegex(ValueError, "no declarado"):
                self.read(markup=self.markup + extra)
        for label in ('<h4 id="sub-2">', '<h4 data-mc-part="2">', '<h4>Otro</h4><h4>'):
            with self.subTest(label=label), self.assertRaisesRegex(ValueError, "no declarado"):
                self.read(markup=self.markup.replace("<h4>",label,1))

    def test_neither_a_split_panel_nor_a_changed_cell_can_pass(self):
        for old,new in (("Ingresos\n","Ingresos\f"), ("15,40 %\n","15,40 %\f"),
                        ("15,40 %","15,04 %"), ("2026 26","2026 25"), ("Año Valor\n2026","Año Coste\n2026"),
                        ("2025 25","2025 25 Año Valor")):
            with self.subTest(old=old,new=new), self.assertRaises(ValueError):
                self.read(raw=self.raw.replace(old,new))

    def test_shortened_pdf_manifest_or_wrong_page_fails(self):
        with self.assertRaisesRegex(ValueError,"contenido distinto"):
            self.read(mutate=lambda a:a[1].update(text="Ingresos"))
        with self.assertRaisesRegex(ValueError,"posición PDF"):
            self.read(mutate=lambda a:a[1].update(page=2))

    def test_common_template_and_meta_use_the_same_print_rule(self):
        from thesis_identity import identity_layer, FIGURE_PRINT_STYLE
        from thesis_contract import document_nodes
        self.assertIn(FIGURE_PRINT_STYLE,identity_layer(ROOT,"EX","cover"))
        self.assertIn("display:inline-block",FIGURE_PRINT_STYLE)
        article=(ROOT/"research/meta/2026-12-20/index.html").read_text(encoding="utf-8")
        self.assertEqual(article.count(FIGURE_PRINT_STYLE),1)
        self.assertEqual(len(document_nodes(Tree(article).root,load_thesis_framework())),389)


if __name__=="__main__":
    unittest.main()
