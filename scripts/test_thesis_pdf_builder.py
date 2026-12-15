"""Quality gate for all publicly reproducible corporate thesis PDFs."""
from collections import Counter
from html.parser import HTMLParser
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from reportlab.pdfgen.canvas import Canvas

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("build_thesis_pdfs",ROOT/"scripts/build_thesis_pdfs.py")
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

class ThesisPDFTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.theses=json.loads((ROOT/"data/public-theses.json").read_text("utf8"))
        cls.reports=json.loads((ROOT/"data/thesis-reports.json").read_text("utf8"))

    def test_canonical_eight_full_and_twenty_two_summary(self):
        records,approved=mod.verify(self.theses,self.reports)
        self.assertEqual(len(records),30)
        self.assertEqual(set(approved),{"ADBE","CAT","HIMS","MSFT","META","NAUT","PLTR","SYM"})
        self.assertEqual(len(records)-len(approved),22)

    def test_hims_dated_horizon_and_complete_source_tables(self):
        records,approved=mod.verify(self.theses,self.reports)
        row=next(r for r in records if r["ticker"]=="HIMS")
        self.assertEqual(mod.valuation_horizon_years(row),1853/365.25)
        self.assertEqual(mod.valuation_horizon_years({}),5)
        self.assertEqual(row["priceFor15"],row["baseTarget"]/1.15**mod.valuation_horizon_years(row))
        blocks=mod.canonical_source_blocks(approved["HIMS"]["source_text"])
        self.assertGreaterEqual(sum(kind=="table" for kind,value in blocks),10)
        self.assertEqual(sum(kind=="figure" for kind,value in blocks),3)
        self.assertTrue(mod.uses_web_mirror("HIMS", approved["HIMS"]))
        self.assertTrue(mod.uses_web_mirror("ADBE", approved["ADBE"]))
        for ticker in approved:
            self.assertTrue(mod.uses_web_mirror(ticker, approved[ticker]))
        self.assertFalse(mod.uses_web_mirror("6268"))
        self.assertTrue(mod.uses_web_mirror("MSFT", dict(approved["MSFT"], framework_version="current")))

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
        self.assertTrue(any("Escenario histórico" in str(t[0]) and "386,86" in str(t) and "866,02" in str(t) for t in adobe))
        self.assertTrue(any("Rentabilidad exigida durante cinco años" in str(t[0]) and "331,80" in str(t) for t in adobe))
        self.assertTrue(any("Hipótesis de salida" in str(t[0]) and "183,76" in str(t) and "−5,73%" in str(t) for t in adobe))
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
            "MILLONES USD":"Lectura financiera",
            "PRECIO TEÓRICO":"Umbrales de entrada a cinco años",
        }
        body_pages={}
        appendix_tables=Counter()
        appendix_rows=Counter()
        draw_table=mod.Table.drawOn
        draw_paragraph=mod.Paragraph.drawOn

        def cell_text(cell):
            paragraph=cell[0] if isinstance(cell,tuple) else cell
            return paragraph.getPlainText()

        def capture_table(table, canvas, *args, **kwargs):
            header=table._cellvalues[0]
            appendix_tables[(tuple(map(cell_text,header)),len(table._cellvalues))]+=1
            for row in table._cellvalues[1:]:
                appendix_rows[(tuple(map(cell_text,header)),tuple(map(cell_text,row)))]+=1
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
                    appendix_rows.clear()
                    original=approved.get(ticker,{})
                    mod.report_pdf(record,original,Path(d)/(ticker+".pdf"),financial_by_ticker.get(ticker))
                    for title,tables in body_pages.items():
                        if record.get("targetDate") and title=="Umbrales de entrada a cinco años":
                            title="Umbrales de entrada hasta "+record["targetDate"]
                        self.assertEqual([page for page,_ in tables],[heading_pages[title]],title)
                    periods=financial_by_ticker.get(ticker,{}).get("periods",[])
                    if periods:
                        period=max(periods,key=lambda entry:entry["period_end"])
                        page,names=body_pages["Lectura financiera"][0]
                        self.assertEqual(heading_pages[period["label"]+" · cierre "+period["period_end"]],page)
                        self.assertEqual(len(names),len(period["revenue_sources"])+len(period["expenses"])+2)
                        self.assertEqual(names[-1],"Resultado operativo")
                    if any(mod.numeric(record.get(key)) for key in ("bearTarget","baseTarget","bullTarget")):
                        self.assertEqual(len(drawn),1,"One generated valuation table, regardless of research tables in Resumen")
                        self.assertEqual(heading_pages["Valoración y escenarios"],drawn[0][0])
                        self.assertEqual(drawn[0][1],["Bajista","Central","Alcista"])
                        self.assertTrue(all(len(names)==3 for _,names in drawn),drawn)
                    tables=mod.canonical_source_blocks(original.get("source_text",""))
                    expected=Counter((tuple(rows[0]),tuple(row)) for kind,rows in tables if kind=="table" for row in rows[1:])
                    for signature,count in expected.items():
                        self.assertEqual(appendix_rows[signature],count,signature)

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
                        if record.get("targetDate") and title=="Retorno acumulado del precio en cinco años":
                            title="Retorno acumulado del precio hasta "+record["targetDate"]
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
            expected=[item["drive_id"] for item in originals]+[item[key] for item in originals for key in ("pdf_drive_id","txt_drive_id","csv_drive_id","zip_drive_id") if key in item]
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

    def test_hims_pdf_archive_includes_all_formats_and_408_unique_links(self):
        inventory=self.theses["official_documents"]["records"]["HIMS"]
        self.assertEqual(len(inventory),277)
        groups=mod.official_document_groups(self.theses,"HIMS")
        counts=Counter()
        for label,documents in groups:
            counts[label.split(" / ")[0]]+=len(documents)
        self.assertEqual(counts,{"PDF · lectura":197,"HTML · originales":130,"TXT · anexos y envíos completos":71,"JSON · datos oficiales":9,"CSV · tablas de consulta":1})
        documents=[item for _,items in groups for item in items]
        self.assertEqual(len(documents),408)
        self.assertEqual(len({item["drive_id"] for item in documents}),408)
        self.assertEqual(len({item.get("source_drive_id",item["drive_id"]) for item in documents}),277)
        self.assertEqual(groups[0][0],"PDF · lectura / Contratos y anexos")
        self.assertTrue(any(label.endswith(" / Mercado y cotización") for label,_ in groups))
        self.assertTrue(any(label.endswith(" / Comparables") for label,_ in groups))
        self.assertEqual(sum(item["title"].endswith(" · extracto del PDF oficial") for item in documents),3)
        self.assertEqual(sum(item["title"].endswith(" · completo con anexos") for item in documents),2)
        self.assertEqual(sum(item["title"].endswith(" · envío SEC completo") for item in documents),2)
        self.assertEqual(sum(item["title"].endswith(" · tabla derivada del JSON oficial") for item in documents),1)
        for label,documents in groups:
            if label.startswith("PDF ·"):
                self.assertTrue(all(item["format"]=="pdf" for item in documents))
        for value in ("bad",next(x["drive_id"] for x in inventory if x["format"]=="html")):
            corrupted=json.loads(json.dumps(self.theses))
            item=next(x for x in corrupted["official_documents"]["records"]["HIMS"] if "pdf_drive_id" in x)
            item["pdf_drive_id"]=value
            with self.assertRaisesRegex(ValueError,"Unsafe PDF representation"):
                mod.official_document_groups(corrupted,"HIMS")

    @staticmethod
    def document_catalog(documents,other=None,categories=None):
        records={"HIMS":documents}
        if other is not None:
            records["OTHER"]=other
        return {"records":[{"ticker":ticker} for ticker in records],
                "official_documents":{"as_of":"2026-12-06","records":records},
                "official_document_types":categories or {item["drive_id"]:"other" for items in records.values() for item in items}}

    def test_document_schema_supports_native_formats_and_unformatted_legacy(self):
        documents=[{"title":"Documento "+fmt,"drive_id":str(i)*24,"format":fmt}
                   for i,fmt in enumerate(("pdf","html","txt","json","csv","zip"),1)]
        documents.append({"title":"Documento sin formato","drive_id":"7"*24})
        catalog=self.document_catalog(documents)
        before=json.dumps(catalog,sort_keys=True)
        groups=mod.official_document_groups(catalog,"HIMS")
        self.assertEqual([label.split(" / ")[0] for label,_ in groups],
                         ["PDF · lectura","HTML · originales","TXT · anexos y envíos completos","JSON · datos oficiales","CSV · tablas de consulta","ZIP · paquete oficial","Formato no identificado"])
        self.assertEqual(json.dumps(catalog,sort_keys=True),before)
        legacy=self.document_catalog([documents[-1]])
        self.assertEqual(mod.official_document_groups(legacy,"HIMS"),[("Otros",[documents[-1]])])
        del legacy["official_document_types"]
        self.assertEqual(mod.official_document_groups(legacy,"HIMS"),[("Otros",[documents[-1]])])

    def test_document_variants_reject_wrong_bases_invalid_ids_and_unknown_fields(self):
        for field,base in (("pdf_drive_id","html"),("txt_drive_id","html"),("csv_drive_id","json"),("zip_drive_id","html")):
            for fmt in (None,"pdf","html","txt","json","csv","zip"):
                if fmt==base:
                    continue
                item={"title":"Documento","drive_id":"a"*24,field:"v"*24}
                if fmt is not None:
                    item["format"]=fmt
                with self.subTest(field=field,format=fmt),self.assertRaises(ValueError):
                    mod.official_document_groups(self.document_catalog([item]),"HIMS")
            for variant in (None,42,"short","x"*101,"https://example.com/"):
                item={"title":"Documento","drive_id":"a"*24,"format":base,field:variant}
                with self.subTest(field=field,variant=variant),self.assertRaises(ValueError):
                    mod.official_document_groups(self.document_catalog([item]),"HIMS")
        base={"title":"Documento","drive_id":"a"*24,"format":"html"}
        for changes in ({"pdf_kind":"extract"},{"pdf_kind":"full","pdf_drive_id":"p"*24},
                        {"pdf_kind":None,"pdf_drive_id":"p"*24},{"unknown":"value"},{"format":"xml"}):
            with self.subTest(changes=changes),self.assertRaises(ValueError):
                mod.official_document_groups(self.document_catalog([{**base,**changes}]),"HIMS")
        item={**base,"pdf_drive_id":"p"*24,"txt_drive_id":"t"*24,"pdf_kind":"extract"}
        groups=mod.official_document_groups(self.document_catalog([item]),"HIMS")
        pdf=next(docs[0] for label,docs in groups if label.startswith("PDF ·"))
        self.assertEqual(pdf["title"],"Documento · extracto del PDF oficial")
        self.assertEqual(item["title"],"Documento")

    def test_document_variant_collisions_are_checked_across_issuers_and_formats(self):
        original={"title":"Informe","drive_id":"a"*24,"format":"html","pdf_drive_id":"p"*24}
        cases=[
            ([{**original,"pdf_drive_id":"a"*24}],None),
            ([original,{"title":"Duplicado","drive_id":"p"*24,"format":"pdf"}],None),
            ([{**original,"txt_drive_id":"p"*24}],None),
            ([original,{"title":"Datos","drive_id":"j"*24,"format":"json","csv_drive_id":"p"*24}],None),
            ([original],[{"title":"Otro original","drive_id":"p"*24,"format":"pdf"}]),
            ([original],[{"title":"Otro informe","drive_id":"b"*24,"format":"html","txt_drive_id":"p"*24}]),
            ([original,dict(original)],None),
        ]
        for documents,other in cases:
            with self.subTest(documents=documents,other=other),self.assertRaises(ValueError):
                mod.official_document_groups(self.document_catalog(documents,other),"HIMS")
        shared={"title":"Mismo original","drive_id":"s"*24,"format":"pdf"}
        self.assertEqual(len(mod.official_document_groups(self.document_catalog([shared],[shared]),"HIMS")[0][1]),1)

    def test_document_limit_is_500_inventory_records_not_representations(self):
        documents=[{"title":"Informe "+str(i),"drive_id":f"base_{i:024d}","format":"html", "pdf_drive_id":f"pdf_{i:024d}"} for i in range(500)]
        catalog=self.document_catalog(documents)
        groups=mod.official_document_groups(catalog,"HIMS")
        self.assertEqual(sum(len(items) for _,items in groups),1000)
        documents.append({"title":"Informe adicional","drive_id":"extra_"+"0"*24,"format":"pdf"})
        with self.assertRaisesRegex(ValueError,"Invalid document inventory"):
            mod.official_document_groups(self.document_catalog(documents),"HIMS")

    def test_hims_pdf_document_links_and_titles_match_the_web_archive(self):
        class DocumentLinks(HTMLParser):
            def __init__(self):
                super().__init__();self.links=[];self.href=None;self.title=[]
            def handle_starttag(self,tag,attrs):
                href=dict(attrs).get("href","")
                if tag=="a" and href.startswith("https://drive.google.com/file/d/"):
                    self.href=href;self.title=[]
            def handle_data(self,text):
                if self.href is not None:
                    self.title.append(text)
            def handle_endtag(self,tag):
                if tag=="a" and self.href is not None:
                    self.links.append((self.href,"".join(self.title)));self.href=None
        script=r'''
import {readFileSync} from "node:fs";
import {join} from "node:path";
import {pathToFileURL} from "node:url";
const {verifyOfficialThesisDocuments,renderThesisDocumentArchive}=await import(pathToFileURL(join(process.argv[1],"src/public-theses.mjs")).href);
const catalog=JSON.parse(readFileSync(0,"utf8"));
const documents=verifyOfficialThesisDocuments(catalog.official_documents,new Set(catalog.records.map(r=>r.ticker)),catalog.official_document_types);
process.stdout.write(renderThesisDocumentArchive("HIMS",documents.get("HIMS")));
'''
        result=subprocess.run(["node","--input-type=module","-e",script,str(ROOT)],input=json.dumps(self.theses),text=True,capture_output=True,check=True,timeout=30)
        parser=DocumentLinks();parser.feed(result.stdout)
        groups=mod.official_document_groups(self.theses,"HIMS")
        expected=[("https://drive.google.com/file/d/"+item["drive_id"]+"/view",item["title"]) for _,documents in groups for item in documents]
        self.assertEqual(parser.links,expected)
        self.assertIn("277 registros documentales",result.stdout)
        self.assertIn("Los formatos agrupados se muestran bajo el mismo registro.",result.stdout)
        self.assertNotIn("Las distintas versiones de un documento se cuentan una sola vez.",result.stdout)
        self.assertEqual(len(parser.links),408)

    def test_hims_rendered_pdf_contains_all_links_and_the_record_count(self):
        groups=mod.official_document_groups(self.theses,"HIMS")
        expected={"https://drive.google.com/file/d/"+item["drive_id"]+"/view" for _,documents in groups for item in documents}
        record=next(item for item in self.theses["records"] if item["ticker"]=="HIMS")
        urls=set();drawn=[]
        link=Canvas.linkURL;draw=mod.Paragraph.drawOn
        def capture_link(canvas,url,*args,**kwargs):
            urls.add(url)
            return link(canvas,url,*args,**kwargs)
        def capture_text(paragraph,canvas,*args,**kwargs):
            drawn.append(paragraph.getPlainText())
            return draw(paragraph,canvas,*args,**kwargs)
        with tempfile.TemporaryDirectory() as d,patch.object(Canvas,"linkURL",capture_link),patch.object(mod.Paragraph,"drawOn",capture_text):
            output=Path(d)/"HIMS.pdf"
            mod.report_pdf(record,None,output,document_groups=groups)
            self.assertTrue(output.read_bytes().startswith(b"%PDF"))
        self.assertEqual(urls,expected)
        self.assertIn("277 registros documentales. Los formatos agrupados se muestran bajo el mismo registro. Los extractos PDF y las tablas derivadas se identifican en sus enlaces.",drawn)
        self.assertFalse(any("Las distintas versiones de un documento se cuentan una sola vez." in text for text in drawn))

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

