"""Content parity for the Chrome PDF made from the public web renderer."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_thesis_pdfs", ROOT / "scripts/build_thesis_pdfs.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class WebMirrorTests(unittest.TestCase):
    def test_printed_content_contract_covers_prose_cells_figures_and_expanded_notes(self):
        html = """<article><nav><p>Navigation</p></nav>
        <div class="thesis-report-actions"><strong>Download</strong></div>
        <h2>Valoración</h2><p>Flujo <strong>7.373,46</strong> MUSD.</p>
        <table><tr><th>Origen</th><td>EBIT × (1 − tasa)</td></tr></table>
        <svg class="financial-sankey-wide"><text>6.760 MUSD</text></svg>
        <svg class="financial-sankey-compact"><text>Duplicado móvil</text></svg>
        <details open><summary>Fuentes</summary><p>Nota completa.</p></details></article>"""
        blocks = builder.mirror_text_blocks(html)
        for value in ("Valoración", "Flujo 7.373,46 MUSD.", "EBIT × (1 − tasa)", "6.760 MUSD", "Nota completa."):
            self.assertIn(value, blocks)
        self.assertNotIn("Navigation", blocks)
        self.assertNotIn("Download", blocks)
        self.assertNotIn("Duplicado móvil", blocks)
        self.assertEqual(builder.verify_mirror_text(html, "\n".join(blocks)), len(blocks))

    def test_missing_table_value_or_disclaimer_fails_the_build(self):
        html = "<article><h2>Escenarios</h2><table><tr><td>123,45 USD</td></tr></table><p>Hipótesis, no garantía.</p></article>"
        with self.assertRaisesRegex(RuntimeError, "missing 1"):
            builder.verify_mirror_text(html, "Escenarios\n123,46 USD\nHipótesis, no garantía.")
        with self.assertRaisesRegex(RuntimeError, "missing 1"):
            builder.verify_mirror_text(html, "Escenarios\n123,45 USD")

    def test_pdf_typography_changes_do_not_change_the_content(self):
        html = "<p>Fórmula: (1 − 22 %) × FCF⁵.</p>"
        self.assertEqual(builder.verify_mirror_text(html, "FÓRMULA: (1 - 22 %)\n× FCF5."), 1)

    def test_mathml_formula_matches_printed_math_without_the_latex_annotation(self):
        html = (r'<li><math><semantics><msqrt><mfrac><mn>9</mn><mn>4</mn></mfrac>'
                r'</msqrt><annotation encoding="application/x-tex">\sqrt{\frac{9}{4}}</annotation>'
                r'</semantics></math></li>')
        self.assertEqual(builder.verify_mirror_text(html, "√9\n4"), 1)
        with self.assertRaisesRegex(RuntimeError, "missing 1"):
            builder.verify_mirror_text(html, "√9")


    def test_adbe_research_can_change_without_fixed_fact_checks(self):
        reports = json.loads((ROOT / "data/thesis-reports.json").read_text())
        candidate = copy.deepcopy(reports)
        adobe = next(row for row in candidate["reports"] if row["ticker"] == "ADBE")
        adobe["source_text"] = adobe["source_text"].replace("Topaz Labs", "Adquisición revisada").replace("19,57%", "20,11%")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "reports.json"
            path.write_text(json.dumps(candidate, ensure_ascii=False))
            html = builder.render_web_report_html(
                "ADBE", ROOT / "data/public-theses.json", path,
                ROOT / "data/provisional-thesis-reports.json", ROOT / "data/financial-sankeys.json")
        self.assertIn('data-thesis="ADBE"', html)
        for section in builder.LEGACY_SECTION_IDS:
            self.assertIn('id="report-' + section + '"', html)
        for section in builder.SECTION_IDS - builder.LEGACY_SECTION_IDS:
            self.assertNotIn('id="report-' + section + '"', html)
        self.assertIn("financial-sankey-wide", html)
        self.assertIn("report-documents", html)
        self.assertNotIn("<details open open", html)
        self.assertGreater(len(builder.mirror_text_blocks(html)), 100)
        # A single shared renderer keeps the scientific tables and figures in
        # the PDF; there is no second editorial/PDF-only version to drift.
        script = (ROOT / "scripts/build_thesis_pdfs.py").read_text()
        self.assertIn("const article = renderThesisReport(", script)
        self.assertNotIn('article.includes("19,57%")', script)


if __name__ == "__main__":
    unittest.main()
