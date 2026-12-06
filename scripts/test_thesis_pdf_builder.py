"""Quality gate for all publicly reproducible corporate thesis PDFs."""
from collections import Counter
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("build_thesis_pdfs",ROOT/"scripts/build_thesis_pdfs.py")
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

class ThesisPDFTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.theses=json.loads((ROOT/"data/public-theses.json").read_text("utf8"))
        cls.reports=json.loads((ROOT/"data/thesis-reports.json").read_text("utf8"))

    def test_canonical_seven_full_and_nineteen_summary(self):
        records,approved=mod.verify(self.theses,self.reports)
        self.assertEqual(len(records),27)
        self.assertEqual(set(approved),{"ADBE","CAT","MSFT","META","NAUT","PLTR","SYM"})
        self.assertEqual(len(records)-len(approved),20)

    def test_visual_explainers_and_semantic_source_tables(self):
        rows,approved=mod.verify(self.theses,self.reports)
        msft=next(x for x in rows if x["ticker"]=="MSFT")
        self.assertIsNotNone(mod.trajectory_chart(msft))
        self.assertIsNotNone(mod.accumulated_chart(msft))
        self.assertIsNotNone(mod.entry_chart(msft))
        blocks=mod.canonical_source_blocks(approved["MSFT"]["source_text"])
        tables=[data for kind,data in blocks if kind=="table"]
        self.assertTrue(any(len(row)==4 for table in tables for row in table))
        self.assertTrue(any(kind=="heading" and "Resumen ejecutivo" in value for kind,value in blocks if isinstance(value,str)))
        meta=mod.canonical_source_blocks(approved["META"]["source_text"])
        self.assertTrue(any(kind=="table" and any("Referencia del informe" in str(cell) for row in value for cell in row)
                            for kind,value in meta if isinstance(value,list)))
        no_values={"referencePrice":None,"bearTarget":None,"baseTarget":None,"bullTarget":None}
        self.assertIsNone(mod.trajectory_chart(no_values))
        self.assertIsNone(mod.accumulated_chart(no_values))
        self.assertIsNone(mod.entry_chart(no_values))

    def test_snapshot_structured_matrices_across_complete_issuers(self):
        records,approved=mod.verify(self.theses,self.reports)
        matrices={}
        for ticker,report in approved.items():
            tokens=mod.canonical_source_blocks(report["source_text"])
            matrices[ticker]=[value for kind,value in tokens if kind=="table"]
            self.assertTrue(matrices[ticker],ticker)
        msft=matrices["MSFT"]
        self.assertTrue(any("EV/FCF IDC implícito" in str(t[0]) for t in msft))
        self.assertTrue(any("132,63 USD" in str(t) for t in msft))
        self.assertTrue(any("106,20 USD" in str(t) for t in msft))
        adobe=matrices["ADBE"]
        self.assertTrue(any("386,86 USD" in str(t) and "866,02 USD" in str(t) for t in adobe))
        self.assertTrue(any("331,80 USD" in str(t) for t in adobe))
        pltr=matrices["PLTR"]
        self.assertTrue(any("107,59 USD" in str(t) for t in pltr))
        cat=matrices["CAT"]
        self.assertTrue(any("16,19×" in str(t) for t in cat))
        self.assertTrue(any("439 USD" in str(t) for t in cat))
        meta=matrices["META"]
        self.assertTrue(any("Referencia del informe" in str(t) for t in meta))
        msft_labels=[v for kind,v in mod.canonical_source_blocks(approved["MSFT"]["source_text"]) if kind=="heading"]
        self.assertIn("Riesgos prioritarios",msft_labels)
        self.assertIn("Indicadores a vigilar",msft_labels)
        self.assertIsNone(mod.snapshot_inline_tokens("Precio de referencia no acreditado: 300 USD"))
        self.assertIsNone(mod.snapshot_run_tokens(["No hay datos"],0))

    def test_private_workpaper_links_are_rejected(self):
        broken={"schema":self.reports["schema"],"reports":[{
            "ticker":"MSFT","publication_gate":"approved",
            "source_text":"a"*600+" https://docs.google.com/internal"}]}
        with self.assertRaises(ValueError):
            mod.verify(self.theses,broken)

    def test_provisional_is_separate_and_rejects_unratified_values(self):
        records,approved=mod.verify(self.theses,self.reports)
        doc=json.loads((ROOT/"data/provisional-thesis-reports.json").read_text("utf8"))
        provisional=mod.verify_provisional(doc,records,approved)
        self.assertNotIn("SYM",provisional)
        sym=next(row for row in records if row["ticker"]=="SYM")
        self.assertEqual(approved["SYM"]["gate_status"],"5/5")
        self.assertAlmostEqual(sym["baseTarget"],10.29)
        self.assertAlmostEqual(sym["priceFor15"],5.12)
        candidate={"schema":doc["schema"],"reports":[{"ticker":"SYM","publication_gate":"pending",
            "gate_status":"2/5","source_text":"Texto de prueba provisional. "*25}]}
        rows=[dict(row) for row in records]
        sample=next(row for row in rows if row["ticker"]=="SYM")
        sample["thesisStatus"]="INVESTIGACIÓN PROVISIONAL"
        for field in ("bearTarget","baseTarget","bullTarget","bearCagr","baseCagr","bullCagr","priceFor15"):
            sample[field]=None
        other_approved={key:value for key,value in approved.items() if key!="SYM"}
        self.assertIn("SYM",mod.verify_provisional(candidate,rows,other_approved))
        with self.assertRaises(ValueError):mod.verify_provisional(candidate,rows,approved)
        sample["baseTarget"]=100
        with self.assertRaises(ValueError):mod.verify_provisional(candidate,rows,other_approved)
        with tempfile.TemporaryDirectory() as d:
            output=Path(d)/"SYM.pdf"
            mod.report_pdf(sym,approved["SYM"],output)
            self.assertTrue(output.read_bytes().startswith(b"%PDF"))

    def test_reportlab_generates_valid_pdf(self):
        records,approved=mod.verify(self.theses,self.reports)
        with tempfile.TemporaryDirectory() as d:
            output=Path(d)/"MSFT.pdf"
            sample=next(x for x in records if x["ticker"]=="MSFT")
            mod.report_pdf(sample,approved["MSFT"],output)
            self.assertTrue(output.read_bytes().startswith(b"%PDF"))
            self.assertGreater(output.stat().st_size,8000)

    def test_compact_report_tables_stay_with_their_headings(self):
        records,approved=mod.verify(self.theses,self.reports)
        financial=json.loads((ROOT/"data/financial-sankeys.json").read_text("utf8"))
        financial_by_ticker={entry["ticker"]:entry for entry in financial["companies"]}
        drawn=[]
        heading_pages={}
        body_tables={
            "DATO DEL ESTUDIO":"Resumen",
            "MILLONES USD":"Mapa financiero oficial",
            "PRECIO TEÓRICO":"Umbrales de entrada a cinco años",
        }
        body_pages={}
        appendix_tables=Counter()
        draw_table=mod.Table.drawOn
        draw_paragraph=mod.Paragraph.drawOn

        def cell_text(cell):
            paragraph=cell[0] if isinstance(cell,tuple) else cell
            return paragraph.getPlainText()

        def capture_table(table, canvas, *args, **kwargs):
            header=table._cellvalues[0]
            appendix_tables[(tuple(map(cell_text,header)),len(table._cellvalues))]+=1
            section=body_tables.get(cell_text(header[1]))
            if section:
                names=[cell_text(row[0]) for row in table._cellvalues[1:]]
                body_pages.setdefault(section,[]).append((canvas.getPageNumber(),names))
            if cell_text(header[0])=="ESCENARIO" and cell_text(header[1]) in ("OBJETIVO POR ACCIÓN","PRECIO IMPLÍCITO POR ACCIÓN"):
                names=[cell_text(row[0]) for row in table._cellvalues[1:]]
                drawn.append((canvas.getPageNumber(),names))
            return draw_table(table,canvas,*args,**kwargs)

        def capture_heading(paragraph, canvas, *args, **kwargs):
            heading_pages.setdefault(paragraph.getPlainText(),canvas.getPageNumber())
            return draw_paragraph(paragraph,canvas,*args,**kwargs)

        with (tempfile.TemporaryDirectory() as d,
              patch.object(mod.Table,"drawOn",capture_table),
              patch.object(mod.Paragraph,"drawOn",capture_heading)):
            for record in records:
                ticker=record["ticker"]
                with self.subTest(ticker=ticker):
                    drawn.clear()
                    heading_pages.clear()
                    body_pages.clear()
                    appendix_tables.clear()
                    original=approved.get(ticker,{})
                    mod.report_pdf(record,original,Path(d)/(ticker+".pdf"),financial_by_ticker.get(ticker))
                    for title,tables in body_pages.items():
                        self.assertEqual([page for page,_ in tables],[heading_pages[title]],title)
                    periods=financial_by_ticker.get(ticker,{}).get("periods",[])
                    if periods:
                        period=max(periods,key=lambda entry:entry["period_end"])
                        page,names=body_pages["Mapa financiero oficial"][0]
                        self.assertEqual(heading_pages[period["label"]+" · cierre "+period["period_end"]],page)
                        self.assertEqual(len(names),len(period["revenue_sources"])+len(period["expenses"])+2)
                        self.assertEqual(names[-1],"Resultado operativo")
                    if any(mod.numeric(record.get(key)) for key in ("bearTarget","baseTarget","bullTarget")):
                        self.assertEqual(len(drawn),1,"One generated valuation table, regardless of research tables in Resumen")
                        self.assertEqual(heading_pages["Valoración y escenarios"],drawn[0][0])
                        self.assertEqual(drawn[0][1],["Bajista","Central","Alcista"])
                        self.assertTrue(all(len(names)==3 for _,names in drawn),drawn)
                    tables=mod.canonical_source_blocks(original.get("source_text",""))
                    expected=Counter((tuple(rows[0]),len(rows)) for kind,rows in tables if kind=="table")
                    for signature,count in expected.items():
                        self.assertEqual(appendix_tables[signature],count,signature)

    def test_graphics_keep_titles_legends_and_notes_on_their_page(self):
        records,approved=mod.verify(self.theses,self.reports)
        financial=json.loads((ROOT/"data/financial-sankeys.json").read_text("utf8"))
        financial_by_ticker={entry["ticker"]:entry for entry in financial["companies"]}
        figures=[
            ("Precios por escenario para 2031",("BAJISTA","CENTRAL","ALCISTA","Referencia histórica"),None),
            ("Trayectorias matemáticas 2026–2031",("Bajista","Central","Alcista"),
             "La interpolación ilustra un camino constante entre los dos extremos."),
            ("Retorno acumulado del precio en cinco años",("Bajista","Central","Alcista"),
             "Compara el objetivo con el precio histórico y excluye dividendos."),
            ("Referencia, umbral del 15 % y escenario central",("Referencia histórica","Umbral P15","Base FY2031"),
             "El umbral indica qué precio de partida daría ese retorno si se alcanza el objetivo."),
        ]
        text_pages={}
        drawings=[]
        draw_paragraph=mod.Paragraph.drawOn
        draw_drawing=mod.Drawing.drawOn

        def capture_paragraph(paragraph, canvas, *args, **kwargs):
            text_pages.setdefault(paragraph.getPlainText(),[]).append(canvas.getPageNumber())
            return draw_paragraph(paragraph,canvas,*args,**kwargs)

        def capture_drawing(drawing, canvas, *args, **kwargs):
            labels=[element.text for element in drawing.contents if isinstance(element,mod.String)]
            drawings.append((canvas.getPageNumber(),labels))
            return draw_drawing(drawing,canvas,*args,**kwargs)

        with (tempfile.TemporaryDirectory() as d,
              patch.object(mod.Paragraph,"drawOn",capture_paragraph),
              patch.object(mod.Drawing,"drawOn",capture_drawing)):
            for record in records:
                ticker=record["ticker"]
                with self.subTest(ticker=ticker):
                    text_pages.clear()
                    drawings.clear()
                    mod.report_pdf(record,approved.get(ticker),Path(d)/(ticker+".pdf"),financial_by_ticker.get(ticker))
                    targets=[mod.numeric(record.get(key)) for key in ("bearTarget","baseTarget","bullTarget")]
                    expected_figures=figures[:1] if any(targets) else []
                    if all(targets):
                        positive=[label for label,key in (("Bajista","bearTarget"),("Central","baseTarget"),("Alcista","bullTarget"))
                                  if record[key]>0]
                        if positive:
                            title,_,note=figures[1]
                            expected_figures.append((title,positive,note))
                        expected_figures.append(figures[2])
                        title,labels,note=figures[3]
                        if record["priceFor15"]==0:
                            note="Si el objetivo central es cero, ningún precio positivo permite alcanzar el 15 % anual."
                        expected_figures.append((title,labels,note))
                    self.assertEqual(len(drawings),len(expected_figures))
                    for (title,prefixes,note),(page,labels) in zip(expected_figures,drawings):
                        self.assertEqual(text_pages.get(title),[page],title)
                        for prefix in prefixes:
                            self.assertTrue(any(label.startswith(prefix) for label in labels),(title,prefix))
                        if note:
                            self.assertEqual(text_pages.get(note),[page],title)
                    figure_pages=sorted(page for text,pages in text_pages.items()
                                        if text.startswith("Referencia de ilustración del documento original:") for page in pages)
                    notes=text_pages.get("Serie original no reconstruida al no disponer de la tabla fuente.",[])
                    self.assertEqual(sorted(notes),figure_pages)

    def test_naut_competitive_appendix_pdf(self):
        records,approved=mod.verify(self.theses,self.reports)
        record=next(x for x in records if x["ticker"]=="NAUT")
        report=approved["NAUT"]
        blocks=mod.canonical_source_blocks(report["source_text"])
        flattened=str(blocks)
        for term in ("Quantum-Si","Portal Biotech","Glyphic","SEEDS","Perceptive","5,807","18,16 %","772,471","29,322","Validación económica"):
            self.assertIn(term,flattened)
        self.assertEqual((record["bearTarget"],record["baseTarget"],record["bullTarget"]),(0,0.276,1.022))
        with tempfile.TemporaryDirectory() as d:
            output=Path(d)/"NAUT.pdf"
            mod.report_pdf(record,report,output)
            self.assertTrue(output.read_bytes().startswith(b"%PDF"))
            self.assertGreater(output.stat().st_size,8000)

    def test_unified_summary_date_and_grouped_archive_for_all_issuers(self):
        records,approved=mod.verify(self.theses,self.reports)
        inventory=self.theses["official_documents"]["records"]
        for record in records:
            groups=mod.official_document_groups(self.theses,record["ticker"])
            originals=inventory.get(record["ticker"],[])
            expected=[item["drive_id"] for item in originals]+[item["pdf_drive_id"] for item in originals if "pdf_drive_id" in item]
            self.assertEqual(sorted(x["drive_id"] for _,docs in groups for x in docs),sorted(expected))
        record=next(x for x in records if x["ticker"]=="NAUT")
        drawn=[]
        draw=mod.Paragraph.drawOn
        def capture(paragraph,canvas,*args,**kwargs):
            drawn.append(paragraph.getPlainText())
            return draw(paragraph,canvas,*args,**kwargs)
        with tempfile.TemporaryDirectory() as d,patch.object(mod.Paragraph,"drawOn",capture):
            output=Path(d)/"NAUT.pdf"
            mod.report_pdf(record,approved["NAUT"],output,document_groups=mod.official_document_groups(self.theses,"NAUT"))
            self.assertTrue(output.read_bytes().startswith(b"%PDF"))
        summary=drawn.index("Resumen")
        self.assertIn("Fecha de realización: 06/12/2026",drawn[:summary])
        self.assertNotIn(record["businessActivity"],drawn[:summary])
        self.assertFalse(any("Resumen para el comité" in text for text in drawn))
        self.assertIn("Documentación oficial archivada",drawn)
        for item in inventory["NAUT"]:
            self.assertIn(item["title"],drawn)

    def test_hims_pdf_archive_includes_both_formats_without_duplicate_originals(self):
        inventory=self.theses["official_documents"]["records"]["HIMS"]
        self.assertEqual(len(inventory),247)
        groups=mod.official_document_groups(self.theses,"HIMS")
        counts=Counter()
        for label,documents in groups:
            counts[label.split(" / ")[0]]+=len(documents)
        self.assertEqual(counts,{"PDF · lectura":176,"HTML · originales":115,"TXT · anexos y envíos completos":69})
        for label,documents in groups:
            if label.startswith("PDF ·"):
                self.assertTrue(all(item["format"]=="pdf" for item in documents))
        for value in ("bad",next(x["drive_id"] for x in inventory if x["format"]=="html")):
            corrupted=json.loads(json.dumps(self.theses))
            item=next(x for x in corrupted["official_documents"]["records"]["HIMS"] if "pdf_drive_id" in x)
            item["pdf_drive_id"]=value
            with self.assertRaisesRegex(ValueError,"Unsafe PDF representation"):
                mod.official_document_groups(corrupted,"HIMS")

    def test_integrated_research_preserves_original_source_and_all_matrices(self):
        records,approved=mod.verify(self.theses,self.reports)
        for ticker,report in approved.items():
            chunks=mod.partition_thesis_research(report)
            self.assertEqual("\n".join(text for _,_,text in chunks),report["source_text"],ticker)
            original=Counter((tuple(tuple(row) for row in value)) for kind,value in mod.canonical_source_blocks(report["source_text"]) if kind=="table")
            actual=Counter(tuple(tuple(row) for row in value) for section in mod.SECTION_IDS for part in mod.integrated_source_parts(report,chunks,section) for kind,value in mod.canonical_source_blocks(part) if kind=="table")
            self.assertEqual(original,actual,ticker)
        record=next(x for x in records if x["ticker"]=="NAUT")
        drawn=[]
        draw=mod.Paragraph.drawOn
        def capture(paragraph,canvas,*args,**kwargs):
            drawn.append(paragraph.getPlainText())
            return draw(paragraph,canvas,*args,**kwargs)
        with tempfile.TemporaryDirectory() as d,patch.object(mod.Paragraph,"drawOn",capture):
            mod.report_pdf(record,approved["NAUT"],Path(d)/"NAUT.pdf")
        self.assertEqual(drawn.count("Resumen"),1)
        self.assertFalse(any("Anexo · Investigación" in text for text in drawn))
        self.assertLess(drawn.index("Dirección y asignación de capital"),drawn.index("Valoración y escenarios"))
        self.assertLess(drawn.index("Valoración y escenarios"),drawn.index("Conclusión de inversión"))
        self.assertTrue(any("772,471" in text for text in drawn))

    def test_naut_summary_and_final_conclusion_include_extraordinary_case(self):
        records,approved=mod.verify(self.theses,self.reports)
        row=next(x for x in records if x["ticker"]=="NAUT")
        drawn=[]
        draw=mod.Paragraph.drawOn
        def capture(paragraph,canvas,*args,**kwargs):
            drawn.append(paragraph.getPlainText())
            return draw(paragraph,canvas,*args,**kwargs)
        with tempfile.TemporaryDirectory() as d,patch.object(mod.Paragraph,"drawOn",capture):
            mod.report_pdf(row,approved["NAUT"],Path(d)/"NAUT.pdf")
        summary=" ".join(drawn[drawn.index("Resumen"):drawn.index("Negocio y ventajas competitivas")])
        conclusion=" ".join(drawn[drawn.index("Conclusión de inversión"):])
        for section in (summary,conclusion):
            for term in ("5,807 USD","+18,16 %","500 MUSD","37,75 %"):
                self.assertIn(term,section)
        for term in ("SEEDS","Quantum-Si","Portal Biotech","29,322","2,858 USD","772,471","reórdenes"):
            self.assertIn(term,conclusion)
        self.assertEqual((row["bearTarget"],row["baseTarget"],row["bullTarget"],row["extraordinaryTarget"]),(0,0.276,1.022,5.807))

if __name__=="__main__":
    unittest.main()
