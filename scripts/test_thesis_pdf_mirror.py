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


    def test_executive_delivery_is_scoped_and_leaves_every_chart_intact(self):
        from thesis_identity import HANDLE, apply_thesis_identity, sign_figures
        master = (ROOT / "research/hims/framework-2026-12-08.3/edition/index.html").read_text()
        screen = builder.standalone_html(ROOT, master)
        self.assertEqual(apply_thesis_identity(ROOT, "ARCHIVE", screen, False), screen)
        for printing in (True,False):
            raw = builder.standalone_html(ROOT, master, printing=printing)
            html = apply_thesis_identity(ROOT, "HIMS", raw, printing)
            self.assertEqual(html.count('class="midas-front"'), int(printing))
            self.assertEqual(html.count('data-midas-mark="panel"'), 58+int(printing))
            self.assertEqual(html.count('<span data-midas-mark="series"'), 5)
            figures = re.findall(r'<figure\b[^>]*>.*?</figure>',html,re.S)
            self.assertEqual(len(figures),48)
            for before, after in zip(re.findall(r'<figure\b[^>]*>.*?</figure>',raw,re.S),figures):
                self.assertEqual(after.count(HANDLE),1 if 'class="choice-bars"' in before else before.count('<svg'))
                self.assertEqual(re.sub(r'<(text|span) data-midas-mark="(?:panel|series)"[^>]*>'+HANDLE+r'</\1>',"",after),before)
            with self.assertRaises(ValueError):
                sign_figures(html)
            self.assertIn("@top-left{content:url('data:image/svg+xml;base64,", html)
            self.assertIn('@bottom-left{content:"'+HANDLE+'"',html)
            self.assertIn(('<span>'+HANDLE+'</span>')*4,html)
            if printing:
                self.assertLess(html.index('class="midas-front"'),html.index('<header class="review-cover">'))
                for code in ("6-6","9-1","9-5","9-10-1","11-4"):
                    self.assertIn('href="#sub-'+code+'"',html.split('<header class="review-cover">')[0])
        with self.assertRaises(ValueError):
            sign_figures("<figure><svg></svg></figure>")


    def test_hims_pdf_justifies_prose_in_every_chapter(self):
        # The reviewed edition has its own HTML/PDF. Testing the shared CSS
        # alone missed a print override that left-aligned the entire book.
        edition = ROOT / "research/hims/framework-2026-12-08.3/edition"
        markup = (edition / "index.html").read_text(encoding="utf-8")
        # Match every page against the text of the distributed edition, including the
        # amended projections. The original signed inputs are checked by the packager.
        markup = builder.standalone_html(ROOT, markup, printing=True)
        self.assertNotIn('class="previous94"', markup)
        self.assertEqual(markup.count('<section id="sub-'), 99)
        self.assertIn('id="table-first_shortfall"', markup)
        self.assertIn('id="table-calculation_reconciliation"', markup)
        from audit_hims_complete_release import private_pdf
        scratch = tempfile.TemporaryDirectory(prefix="midas-hims-test-")
        self.addCleanup(scratch.cleanup)
        pdf = private_pdf(ROOT, Path(scratch.name))
        boxes = subprocess.run(["pdftotext", "-bbox-layout", str(pdf), "-"],
                               capture_output=True, check=True, timeout=60).stdout
        # Short charts are a single reading unit on paper, including legend and note.
        import unicodedata
        def letters(value):
            return "".join(x for x in unicodedata.normalize("NFKD", value).casefold() if x.isalnum())
        raw = subprocess.check_output(["pdftotext","-raw",str(pdf),"-"], text=True, timeout=60)
        from thesis_identity import HANDLE
        sheets = ["".join(page.split()) for page in raw.rstrip("\f").split("\f")]
        # Verify the four page marks separately from the footer and chart signatures.
        self.assertTrue(all(page.count(HANDLE) >= 5 and page.endswith(HANDLE*4) for page in sheets))
        self.assertEqual(sum(page.count(HANDLE)-5 for page in sheets), 64)
        self.assertEqual(sheets[0].count(HANDLE), 6)
        for i, page in enumerate(sheets, 1):
            self.assertIn("IDEALAB", page[:55])
            self.assertIn(f"MIDAS·{i}/{len(sheets)}"+HANDLE, page[:55])
        rendered = ET.fromstring(boxes).findall(".//{*}page")
        self.assertEqual(len(rendered), len(sheets))
        for number, sheet in enumerate(rendered, 1):
            # Check positions, not just totals. A graph may contain another signature.
            words = [(w.text or "", float(w.attrib["xMin"]), float(w.attrib["yMin"]))
                     for w in sheet.findall(".//{*}word")]
            # A body glyph's ascender can cross y=36 (FY2025 on the first
            # baseline). Test the centre of its bounding box against the header,
            # and still require the complete logo at its actual position.
            logo = [w.text or "" for w in sheet.findall(".//{*}word")
                    if float(w.attrib["xMin"]) < 150 and
                    (float(w.attrib["yMin"])+float(w.attrib["yMax"]))/2 < (75 if number==1 else 36)]
            self.assertTrue(all(float(w.attrib["yMax"]) < (76 if number==1 else 36)
                                for w in sheet.findall(".//{*}word") if w.text in ("IDEA","LAB")
                                and float(w.attrib["xMin"]) < 150 and float(w.attrib["yMin"]) < (75 if number==1 else 36)))
            self.assertEqual("".join(logo), "IDEALAB", number)
            self.assertEqual([word for word,x,y in words if x < 150 and y > 800], [HANDLE], number)
            for left in (83, 344):
                for top in (328, 639):
                    self.assertTrue(any(word.startswith("@") and abs(x-left)<24 and abs(y-top)<28
                                        for word,x,y in words), (number,left,top))
        for label in ("Hims&HersHealth","Esperarevidencia","32,01","16,32","15,75",
                      "04/12/2026","31/12/2031","Plandeladirectiva","62,72","32,81","Invalidación"):
            self.assertIn(label, sheets[0])
        self.assertIn("1.Resumenejecutivo", sheets[1])
        # Ignore only the verified watermark when matching the entire chart text.
        pages = [letters(x.replace(HANDLE,"")) for x in sheets]
        charts = re.findall(r'<figure [^>]*class="m94-fig"[^>]*>(.*?)</figure>', markup, re.S)
        self.assertEqual(len(charts), 12)
        for chart in charts:
            title = re.search(r"<figcaption>(.*?)</figcaption>",chart,re.S)[1]
            if title == "Cómo cambian las hipótesis el precio de salida":
                labels = re.findall(r"<text [^>]+>(.*?)</text>", chart)
                self.assertEqual(len(labels), 10)
                foot = re.search(r"<p>(.*?)</p>", chart, re.S)[1]
                whole = letters(title+"".join(labels)+foot)
                self.assertTrue(any(whole in page for page in pages), title)
                continue
            legend = re.search(r'<div class="m94-key">(.*?)</div>',chart,re.S)[1]
            foot = re.search(r"<small>(.*?)</small>",chart,re.S)[1]
            parts = [letters(html.unescape(re.sub(r"<[^>]+>", "", x))) for x in (title,legend,foot)]
            self.assertTrue(all(parts) and any(all(x in page for x in parts) for page in pages), title)
        # A page break between targets and the signed differences obscures the decision.
        def financial_text(value):
            return "".join(x for x in unicodedata.normalize("NFKC", value).casefold().replace("−","-")
                           if x.isalnum() or x in "-,%")
        numbers = [financial_text(x) for x in raw.split("\f")]
        for table in ("gross_evidence","goal_landing","cost_path","plan_refutation","last_edition944",
                      "table-direction_verdict","table-direction_effect","table-official_exit","table-price_reconciliation"):
            marker = f'<table id="{table}" data-mc-slot="table:'
            self.assertEqual(markup.count(marker),1,table)
            fragment = markup.split(marker,1)[1].split(">",1)[1].split("</table>",1)[0]
            text = financial_text(html.unescape(re.sub(r"<[^>]+>", "",fragment)))
            first = [i+1 for i, page in enumerate(numbers) if text[:48] in page]
            last = [i+1 for i, page in enumerate(numbers) if text[-48:] in page]
            self.assertTrue(text and any(text in page for page in numbers),
                            f"{table}: complete table required on a single page, start {first}, end {last}")
        # Select non-final lines of the same prose paragraph in both
        # columns. The gutter and outer margins are defined on A4 in mm.
        def compact(value):
            return builder.normalize_mirror_text(value).replace("-", "")

        paragraphs = {}
        for chapter, section in re.findall(r'<section id="sub-(\d+)-\d+">(.*?)</section>', markup, re.S):
            for body in re.findall(r'<p(?: class="technical-note")?>(.*?)</p>', section, re.S):
                if "<math" not in body:
                    text = compact(html.unescape(body.partition("<")[0]))
                    if len(text) > 90:
                        paragraphs[text] = int(chapter)
        mm = 72 / 25.4
        seen = set()
        for number, page in enumerate(rendered, 1):
            width = float(page.get("width"))
            lines = page.findall(".//{*}line")
            words = [compact("".join(row.itertext())) for row in lines]
            for row, nxt, first, second in zip(lines, lines[1:], words, words[1:]):
                left = float(row.get("xMin"))
                if len(first) < 18 or len(second) < 3 or abs(left-float(nxt.get("xMin"))) > 1:
                    continue
                column = int(left >= width / 2)
                start = width / 2 + 3 * mm if column else 13 * mm
                if abs(left-start) > 1.5:
                    continue
                chapter = next((c for body, c in paragraphs.items() if first+second in body), None)
                if chapter is None:
                    continue
                end = width - 13 * mm if column else width / 2 - 3 * mm
                self.assertAlmostEqual(float(row.get("xMax")), end, delta=2,
                                       msg=f"HIMS, chapter {chapter}, column {column+1}, page {number}")
                seen.add((chapter, column))
            # Poppler can join two independent lines at the same height into
            # one spanning box. Also check each run of words on either side
            # of the actual 6 mm gutter. Keep all original line checks above.
            edges = (width / 2 - 3 * mm, width / 2 + 3 * mm)
            for column, (start, end) in enumerate(((13 * mm, edges[0]), (edges[1], width - 13 * mm))):
                runs = []
                for row in lines:
                    tokens = row.findall("{*}word")
                    if not any(float(x.get("xMax")) <= edges[0]+1 for x in tokens):
                        continue
                    if not any(float(x.get("xMin")) >= edges[1]-1 for x in tokens):
                        continue
                    if any(float(x.get("xMax")) > edges[0]+1 and float(x.get("xMin")) < edges[1]-1 for x in tokens):
                        continue
                    run = [x for x in tokens if start-1.5 <= float(x.get("xMin")) <= end]
                    if run and abs(float(run[0].get("xMin"))-start) <= 1.5:
                        runs.append((float(run[0].get("yMin")), compact("".join(x.text or "" for x in run)),float(run[-1].get("xMax"))))
                runs.sort()
                for (y, first, right), (ny, second, _) in zip(runs, runs[1:]):
                    if not (0 < ny-y < 20 and len(first) >= 18 and len(second) >= 3):
                        continue
                    chapter = next((c for body,c in paragraphs.items() if first+second in body), None)
                    if chapter is not None:
                        self.assertAlmostEqual(right,end,delta=2,msg=f"HIMS, chapter {chapter}, split line {column+1}, page {number}")
                        seen.add((chapter,column))
        # Poppler can interleave left and right lines on Linux, or split a
        # justified line into several text blocks. Reconstruct the physical
        # baselines from individual words, independently of its block order.
        # Require a matching continuation in the same paragraph and column,
        # and the very same right edge tolerance as the layout checks above.
        raw_boxes = subprocess.check_output(["pdftotext","-raw","-bbox",str(pdf),"-"],timeout=60)
        prose = [(letters(body), c) for body,c in paragraphs.items()]
        raw_seen = set()
        for number, page in enumerate(ET.fromstring(raw_boxes).findall(".//{*}page"),1):
            width = float(page.get("width"))
            words = [(float(w.get("xMin")),float(w.get("yMin")),float(w.get("xMax")),w.text or "")
                     for w in page.findall(".//{*}word")]
            for column, (start,end) in enumerate(((13*mm,width/2-3*mm),(width/2+3*mm,width-13*mm))):
                baselines = []
                for x,y,right,token in sorted(words, key=lambda a:a[1]):
                    if x < start-1.5 or x > end:
                        continue
                    if not baselines or y-baselines[-1][0] > .8:
                        baselines.append((y,[]))
                    baselines[-1][1].append((x,right,token))
                runs = []
                for y,line in baselines:
                    line.sort()
                    if abs(line[0][0]-start) <= 1.5:
                        runs.append((y, letters("".join(w[2] for w in line)), max(w[1] for w in line)))
                for (y,first,right), (ny,second,_) in zip(runs, runs[1:]):
                    if not (0 < ny-y < 20 and len(first)>=18 and len(second)>=3):
                        continue
                    chapters = {c for body,c in prose if first+second in body}
                    if len(chapters)==1:
                        chapter = chapters.pop()
                        self.assertAlmostEqual(right,end,delta=2,
                            msg=f"HIMS, chapter {chapter}, raw column {column+1}, page {number}")
                        raw_seen.add((chapter,column))
        seen.update(raw_seen)
        self.assertEqual(seen, {(i, j) for i in range(1, 14) for j in (0, 1)},
                         msg=f"Raw coverage {sorted(raw_seen)}")
        from audit_hims_complete_release import verify_pestel
        verify_pestel(ROOT, pdf)

    def test_running_page_number_is_not_a_substitute_for_article_text(self):
        article = "<p>Una empresa con ventas recurrentes.</p>"
        raw = "Una empresa con\fMIDAS·2/4\nventas recurrentes."
        self.assertEqual(builder.verify_mirror_text(article, raw), 1)
        with self.assertRaisesRegex(RuntimeError, "missing 1"):
            builder.verify_mirror_text(article, raw.replace("ventas", "compras"))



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
            # Render the same component used by a future framework report,
            # including prose before a wide item and inside a calculation.
            fixture += content + '<div class="calculation-block">' + content + '</div>'
            fixture += '</section></article></main></body></html>'
            page.write_text(builder.reader_print_html(ROOT, fixture), encoding="utf-8")
            subprocess.run([*flags, "--no-pdf-header-footer", "--print-to-pdf=" + str(pdf), page.as_uri()],
                           capture_output=True, check=True, timeout=60)
            boxes = subprocess.run(["pdftotext", "-bbox-layout", str(pdf), "-"],
                                   capture_output=True, check=True, timeout=60).stdout
            printed = ET.fromstring(boxes).find(".//{*}page")
            width = float(printed.get("width"))
            lines = [row for row in printed.findall(".//{*}line")
                     if float(row.get("yMin")) < float(printed.get("height"))-42]
            for col in (0, 1):
                group = [line for line in lines if int(float(line.get("xMin")) > width/2) == col]
                self.assertGreaterEqual(len(group), 6)
                left = [float(line.get("xMin")) for line in group]
                self.assertLess(max(left)-min(left), 2)
                edges = [float(line.get("xMax")) for line in group]
                self.assertLessEqual(sum(max(edges)-x > 2 for x in edges), 2)
                if col == 0:
                    self.assertLess(max(edges), width/2-5)
                else:
                    self.assertGreater(max(edges), width-70)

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
