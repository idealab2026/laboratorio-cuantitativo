"""Content parity for the Chrome PDF made from the public web renderer."""
import copy
import html
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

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


    def test_hims_pdf_justifies_prose_in_every_chapter(self):
        # The reviewed edition has its own HTML/PDF. Testing the shared CSS
        # alone missed a print override that left-aligned the entire book.
        edition = ROOT / "research/hims/framework-2026-12-08.3/edition"
        markup = (edition / "index.html").read_text(encoding="utf-8")
        from audit_hims_complete_release import private_pdf
        scratch = tempfile.TemporaryDirectory(prefix="midas-hims-test-")
        self.addCleanup(scratch.cleanup)
        pdf = private_pdf(ROOT, Path(scratch.name))
        boxes = subprocess.run(["pdftotext", "-bbox-layout", str(pdf), "-"],
                               capture_output=True, check=True, timeout=60).stdout
        # Match narrative text up to its first citation or other inline tag.
        # Avoid using financial values, fixed page numbers or a line count.
        paragraphs = {}
        for chapter, section in re.findall(r'<section id="sub-(\d+)-\d+">(.*?)</section>', markup, re.S):
            for body in re.findall(r"<p>(.*?)</p>", section, re.S):
                text = builder.normalize_mirror_text(html.unescape(body.partition("<")[0]))
                if len(text) > 90:
                    paragraphs[text[:40]] = (int(chapter), text)
        seen = set()
        for number, page in enumerate(ET.fromstring(boxes).findall(".//{*}page"), 1):
            width = float(page.get("width"))
            lines = page.findall(".//{*}line")
            words = [builder.normalize_mirror_text("".join(row.itertext())) for row in lines]
            for i, first in enumerate(words):
                match = paragraphs.get(first[:40])
                if not match:
                    continue
                chapter, rest = match
                left = float(lines[i].get("xMin"))
                for j in range(i, len(lines) - 1):
                    # Only measure a complete line followed by more of the
                    # same paragraph. Exclude last lines and split PDF runs.
                    if not rest.startswith(words[j] + words[j+1]) or not words[j+1]:
                        break
                    if abs(float(lines[j+1].get("xMin")) - left) > 1:
                        break
                    right = width - float(lines[j].get("xMax"))
                    self.assertAlmostEqual(left, right, delta=2, msg=f"HIMS, chapter {chapter}, page {number}")
                    seen.add(chapter)
                    rest = rest[len(words[j]):]
        self.assertEqual(seen, set(range(1, 14)))

    def test_template_and_standalone_prose_on_screen_and_in_print(self):
        # Resolve the cascade at both sides of the former mobile-only rule.
        # This uses the same headless Chrome as the publication pipeline.
        names = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser")
        chrome = os.getenv("MIDAS_PDF_BROWSER") or next(filter(None, map(shutil.which, names)), None)
        self.assertTrue(chrome, "Set MIDAS_PDF_BROWSER to run the layout checks")
        hims = (ROOT / "research/hims/framework-2026-12-08.3/edition/index.html").read_text(encoding="utf-8")
        shared = builder.render_web_report_html(
            "ADBE", ROOT / "data/public-theses.json", ROOT / "data/thesis-reports.json",
            ROOT / "data/provisional-thesis-reports.json", ROOT / "data/financial-sankeys.json")
        probe = """<!doctype html><html lang="es"><meta charset="utf-8">
        <body class="midas-thesis-mode"><main id="app" class="shell">
        <article class="thesis-report" data-thesis-framework="current">
        <section class="thesis-report-section thesis-source-body" id="sub-1-1">
        <p class="thesis-source-paragraph">Texto de muestra.</p>
        <p class="thesis-source-paragraph">Texto con <code>FCF</code> y <math><mi>g</mi></math>.</p>
        <p class="thesis-source-paragraph" id="technical" style="width:270px">Consulte la hoja <code
           style="display:inline-block;width:240px">registro.csv</code> para el detalle.</p>
        <p class="thesis-source-links source-links">Fuentes</p>
        <ul class="thesis-equations"><li class="equation-line">Cálculo</li></ul>
        </section></article></main>"""
        # A long identifier must not stretch the three preceding words.
        # Run the shared helper also embedded in the standalone edition.
        helper = subprocess.run(
            ["node", "--input-type=module", "-e",
             "import {fitTechnicalProse} from './src/thesis-report.mjs'; console.log(fitTechnicalProse.toString())"],
            cwd=ROOT, capture_output=True, check=True, text=True).stdout
        probe += "<script>" + helper + "fitTechnicalProse(document.body);</script>"
        frames = []
        for source in (hims, shared):
            style = source[source.index("<style>"):source.index("</style>") + len("</style>")]
            fixture = html.escape(probe.replace("<body", style + "<body"))
            for width in (320, 360, 390, 640, 641, 1365):
                frames.append(f'<iframe width="{width}" srcdoc="{fixture}"></iframe>')
        script = """<script>
        window.onload = () => {
          for (const frame of document.querySelectorAll('iframe')) {
            const styles = sel => [...frame.contentDocument.querySelectorAll(sel)]
                .map(el => frame.contentWindow.getComputedStyle(el));
            const technical = frame.contentDocument.querySelector('#technical');
            if (technical.querySelectorAll('br.thesis-prose-wrap').length !== 1) return;
            const prose = styles('.thesis-source-paragraph');
            if (prose.length !== 3 || prose.some(s => s.textAlign !== 'justify' || s.textAlignLast !== 'left')
                || styles('.source-links,li').some(s => s.textAlign === 'justify')) return;
          }
          document.body.dataset.prose = 'verified';
        };
        </script>"""
        with tempfile.TemporaryDirectory() as directory:
            page = Path(directory) / "prose.html"
            page.write_text("<!doctype html><meta charset=utf-8><body>" + "".join(frames) + script, encoding="utf-8")
            flags = [chrome, "--headless", "--no-sandbox", "--disable-background-networking",
                     "--disable-dev-shm-usage", "--user-data-dir=" + str(Path(directory) / "profile")]
            output = subprocess.run([*flags, "--dump-dom", page.as_uri()],
                                    capture_output=True, check=True, timeout=60).stdout
            self.assertIn(b'data-prose="verified"', output.split(b"<iframe", 1)[0])

            # Print a long paragraph with the real shared print CSS. Different
            # installed fonts can change the wrapping, so measure the edges.
            pdf = Path(directory) / "sample.pdf"
            text = ("Este párrafo explica cómo se relacionan los ingresos, los costes y el flujo de caja. " * 7)
            content = '<p class="thesis-source-paragraph">' + text + '</p>'
            fixture = shared[:shared.index("<body")] + probe[probe.index("<body"):probe.index("<p ")]
            page.write_text(fixture + content + "</section></article></main></body></html>", encoding="utf-8")
            subprocess.run([*flags, "--no-pdf-header-footer", "--print-to-pdf=" + str(pdf), page.as_uri()],
                           capture_output=True, check=True, timeout=60)
            boxes = subprocess.run(["pdftotext", "-bbox-layout", str(pdf), "-"],
                                   capture_output=True, check=True, timeout=60).stdout
            lines = ET.fromstring(boxes).findall(".//{*}line")
            edges = [float(row.get("xMax")) for row in lines[:-1]]
            self.assertGreaterEqual(len(edges), 3)
            self.assertLess(max(edges) - min(edges), 2)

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
