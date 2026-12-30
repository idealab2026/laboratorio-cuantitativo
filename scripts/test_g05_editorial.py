"""Regression cases for the publication boundary, including the old MSFT defects."""
import copy
import unittest
from g05_editorial import (ROOT, check_web, check_columns, registered, read, check_evidence,
                          CONTRACT, LEGACY_HTML)

EDITION = ROOT / "research/msft/2026-12-15"


class Gate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = (EDITION/"index.html").read_text()
        cls.seal = read(EDITION/"revision.json")
        cls.doc = read(EDITION/"entrega.json")

    def change(self, find, replace):
        self.assertTrue(find in self.page, find)
        with self.assertRaises(ValueError):
            check_web("MSFT",self.page.replace(find,replace,1))

    def test_receipt(self):
        self.assertEqual(self.seal["editorial"]["contract"], CONTRACT)
        check_evidence("MSFT",self.page,self.seal,self.doc["record"],self.doc["downloads"]["pdf"],ROOT)

    def test_msft_navigation_only(self):
        from package_msft import web_edition
        from thesis_contract import Tree
        catalogue = read(ROOT/"data/public-theses.json")
        served = web_edition(self.page,catalogue)
        old, = [e for e in Tree(self.page).root.all("details") if e.id=="report-documents"]
        header = self.page[:old.start].replace('href="#sub-12-1">Documentación oficial',
                                               'href="#report-documents">Documentación oficial')
        self.assertTrue(served.startswith(header))
        self.assertIn('href="#report-documents">Documentación oficial',header)
        self.assertTrue(served.endswith(self.page[old.end:]))
        self.assertEqual(check_web("MSFT",served)["web"],read(ROOT/"docs/G05_EDITIONS.json")["MSFT"]["archive_web_sha256"])
        root, = [e for e in Tree(served).root.all("details") if e.id=="report-documents"]
        headings = [h.text for h in root.all("div") if h.attrs.get("role")=="heading"]
        self.assertEqual(headings,["1. Fuentes de la valoración","2. Archivo por tipo de documento"])
        groups = [g for g in root.all("details") if "data-source-type" in g.attrs]
        self.assertEqual([len(list(g.all("li"))) for g in groups],[14,4,4,18,7,1,5,7,6,2,3])
        links = [a.attrs["href"] for g in groups for a in g.all("a")]
        self.assertEqual(len(set(links)),71)
        self.assertNotIn("drive.google.com",root.raw)
        self.assertIn('type="search"',root.raw)
        self.assertTrue(all(a.attrs["href"] in links for a in old.all("a") if a.attrs["href"].startswith("https:")))

    def test_meta_navigation_only(self):
        from package_meta import EDITION, web_edition
        from thesis_contract import Tree
        page = (EDITION/"index.html").read_text()
        catalogue = read(ROOT/"data/public-theses.json")
        served = web_edition(page,catalogue)
        old, = [e for e in Tree(page).root.all("details") if e.id=="report-documents"]
        shortcut = ' <a href="#report-documents">Documentación oficial</a>'
        self.assertIn(shortcut,served)
        self.assertTrue(served.replace(shortcut,"",1).startswith(page[:old.start]))
        self.assertTrue(served.endswith(page[old.end:]))
        self.assertEqual(check_web("META",served)["web"],read(ROOT/"docs/G05_EDITIONS.json")["META"]["archive_web_sha256"])
        root, = [e for e in Tree(served).root.all("details") if e.id=="report-documents"]
        headings = [h.text for h in root.all("div") if h.attrs.get("role")=="heading"]
        self.assertEqual(headings,["1. Fuentes de la valoración","2. Archivo por tipo de documento"])
        groups = [g for g in root.all("details") if "data-source-type" in g.attrs]
        self.assertEqual([len(list(g.all("li"))) for g in groups],[29,1,3,19,10,6,8,14,7,26,7])
        links = [a.attrs["href"] for g in groups for a in g.all("a")]
        self.assertEqual(len(links),130)
        self.assertEqual(len(set(links)),len(links))
        self.assertTrue(all(a.attrs["href"] in links for a in old.all("a")))
        self.assertIn('type="search"',root.raw)
        self.assertNotIn("drive.google.com",root.raw)
        self.assertIn("K2412 · FY2024",root.raw)
        self.assertIn("Acceso restringido",root.raw)
        titles = [a.attrs["title"] for g in groups for a in g.all("a")]
        for doc in catalogue["official_documents"]["records"]["META"]:
            self.assertEqual(sum(title.startswith(doc["title"]+" · ") for title in titles),1)
            self.assertNotIn(doc["drive_id"],root.raw)

    def test_other_template_and_other_reader(self):
        self.change('/* MIDAS editorial review', '/* Separate design')
        self.change('src/thesis-reader.css?v=', 'src/custom.css?v=')
        self.change('src/thesis-reader.mjs?v=', 'src/custom.mjs?v=')


    def test_sankey_renderer_and_actual_geometry(self):
        from midas_sankey import verify
        import re
        self.assertEqual(len(verify(self.page)),6)
        for key in ("business_sankey", "income_sankey", "income_sankey_nonop"):
            pat=rf'(data-mc-key="chart:{key}".*?<svg\b)(.*?)(</svg>)'
            invalid,n=re.subn(pat,lambda m:m[1]+m[2].replace('width="1200"','width="670"',1)+m[3],self.page,flags=re.S)
            self.assertEqual(n,1)
            with self.assertRaisesRegex(ValueError,"Sankey distinto"):
                check_web("MSFT",invalid)
        self.change('data-midas-sankey="HIMS-SANKEY-2026-12-16.3"', 'data-midas-sankey="inventado"')

    def test_sankey_product_detail_blocks_geography_substitution(self):
        from midas_sankey import verify, render
        import re
        spec=verify(self.page)["income_sankey"]
        spec["period"]["origins"]=[["EE. UU.",49459],["Otros países",42820]]
        spec["period"]["basis"]="Geografía"
        invalid=re.sub(r'(<figure data-mc-key="chart:income_sankey"[^>]*>.*?)<svg\b.*?</svg>',
                       lambda m:m[1]+render(spec),self.page,count=1,flags=re.S)
        with self.assertRaisesRegex(ValueError,"desglose económico completo"):
            check_web("MSFT",invalid)

    def test_column_geometry(self):
        check_columns([(36.8,289.2),(306.2,558.7)])
        for lines in ([(36.8,558.7)],[(36.8,289.2)],[(36.8,289.2),(298,558)]):
            with self.assertRaises(ValueError):
                check_columns(lines)

    def test_wrong_95_columns_same_number(self):
        for key, actual, wrong in (("official_exit", "EV / FCF", "EV / EBIT"),
                                   ("price_reconciliation", "Contraste", "Precio")):
            prefix, marker, body = self.page.partition('data-mc-key="table:' + key + '"')
            self.assertIn(">"+actual+"</th>",body.split("</thead>",1)[0])
            invalid = prefix + marker + body.replace(">"+actual+"</th>", ">"+wrong+"</th>",1)
            with self.assertRaisesRegex(ValueError, "columnas reales de 9.5"):
                check_web("MSFT",invalid)

    def test_missing_cover_or_bad_anchor(self):
        self.change('class="midas-front"', 'class="solo-titulo"')
        self.change('href="#sub-11-4"', 'href="#sub-9-5"')
        self.change('<span>@IdeaLabES</span>', '<span></span>')

    def test_folio_and_private_proof_binding(self):
        for key in ["verified_folios","two_column_chapters","page_marks","independent_review","receipt","record"]:
            seal = copy.deepcopy(self.seal)
            seal["editorial"][key] = 0
            with self.subTest(key=key),self.assertRaises(ValueError):
                check_evidence("MSFT",self.page,seal,self.doc["record"],self.doc["downloads"]["pdf"],ROOT)

    def test_no_silent_promotion(self):
        # Neither a new company nor a new page under a previous symbol is exempt.
        for ticker, data in [("NUEVA",{}),("ADBE",{}),("META",{"version":"nueva"})]:
            with self.assertRaises(ValueError):
                registered({ticker:data},{ticker:"changed"},{})
        with self.assertRaises(ValueError):
            registered({"NUEVA":{}},{},{})
        with self.assertRaises(ValueError):
            registered({},{"NUEVA":"orphan"},{})
        registered({"PLTR":{}},{"PLTR":LEGACY_HTML["PLTR"]},{})


class CurrencyAndCashFlow(unittest.TestCase):
    def test_jpy_preserves_flow_widths_and_rejects_relabelled_amounts(self):
        from midas_sankey import verify, render
        source = (ROOT / "research/6268/2026-12-29/index.html").read_text()
        specs = verify(source)
        self.assertEqual(len(specs), 6)
        for spec in specs.values():
            self.assertEqual(spec["currency"], "JPY")
            yen = render(spec)
            usd = render({k:v for k,v in spec.items() if k != "currency"})
            self.assertNotIn(" M USD", yen)
            self.assertEqual(usd.split("data-sankey-spec=", 1)[1].split('">', 1)[1],
                             yen.split("data-sankey-spec=", 1)[1].split('">', 1)[1]
                             .replace(" M JPY"," M USD").replace("data-amount-mjpy","data-amount-musd"))
        self.assertIn('data-amount-mjpy=', source)
        with self.assertRaises(ValueError):
            verify(source.replace(" M JPY</title>", " M USD</title>", 1))
        with self.assertRaises(ValueError):
            render(dict(specs["business_sankey"], currency="invalid"))

    def test_nabtesco_cash_and_dividend_changes_are_detected(self):
        from package_6268 import EDITION, verify_model
        model, row = read(EDITION / "calculos.json"), read(EDITION / "entrega.json")["record"]
        verify_model(model, row)
        for field in ("opening", "irr", "entry", "dcf", "px", "divs"):
            changed = copy.deepcopy(model)
            changed["cases"][1][field] += .01
            with self.subTest(field=field), self.assertRaises(ValueError):
                verify_model(changed, row)


class MpMaterials(unittest.TestCase):
    def test_mp_rebuilds_claims_and_rejects_mismatches(self):
        from package_mp import EDITION, verify_model
        model, row = read(EDITION / "calculos.json"), read(EDITION / "entrega.json")["record"]
        verify_model(model, row)
        for key in ("px", "cagr", "dcf", "shares", "entry", "bridge", "dc"):
            changed = copy.deepcopy(model)
            changed["scenarios"][1][key] += .01
            with self.subTest(key=key), self.assertRaises(ValueError):
                verify_model(changed, row)
        for year, field in ((2027, "outside"), (2028, "need"), (2029, "advances"),
                            (2030, "paid"), (2030, "cover"), (2031, "ppa")):
            changed = copy.deepcopy(model)
            changed["scenarios"][0]["rows"][year-2027][field] += .01
            with self.subTest(field=field), self.assertRaises(ValueError):
                verify_model(changed, row)
        for key in ("referencePrice", "extraordinaryTarget", "baseCagr", "priceFor15"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                verify_model(model, dict(row, **{key:row[key]+.01}))
        changed = copy.deepcopy(model)
        changed["tests"]["Sin capital externo"]["px"] = 30.62
        with self.assertRaises(ValueError):
            verify_model(changed, row)

    def test_mp_external_case_keeps_financing_and_releases_working_capital(self):
        from package_mp import EDITION, verify_model
        model, row = read(EDITION / "calculos.json"), read(EDITION / "entrega.json")["record"]
        for index, key in [(0, "sales"), (0, "ebit"), (0, "independence"), (1, "funds"),
                           (1, "shares"), (2, "equity"), (4, "cash")]:
            changed = copy.deepcopy(model)
            scenario = changed["sector"]["methodResult"]["scenarios"]["external"]
            scenario["rows"][index][key] += .01
            with self.subTest(index=index, key=key), self.assertRaises(ValueError):
                verify_model(changed, row)
        with self.assertRaises(ValueError):
            verify_model(model, dict(row, valuationStatus="PREVISIÓN"))


class VistaMethodAndFunding(unittest.TestCase):
    def test_vista_rejects_an_unfunded_price_and_mutated_inputs(self):
        from package_vist import EDITION, verify_model
        model, row = read(EDITION / "calculos.json"), read(EDITION / "entrega.json")["record"]
        verify_model(model, row)
        for path in (("cases", 1, "dcf"), ("cases", 1, "bridge"), ("cases", 2, "quarters", 8, 2),
                     ("crisis", "px"), ("sector", "methodResult", "externalPrice"),
                     ("supplement", "timing", "balance", 1)):
            changed = copy.deepcopy(model)
            target = changed
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = (target[path[-1]] or 0) + .1
            with self.subTest(path=path), self.assertRaises(ValueError):
                verify_model(changed, row)
        with self.assertRaises(ValueError):
            verify_model(model, dict(row, valuationStatus="Seguimiento"))

    def test_vista_financial_sankey_preserves_functional_ebit(self):
        from midas_sankey import verify
        from package_vist import EDITION
        source = (EDITION / "index.html").read_text()
        specs = verify(source)
        self.assertEqual(specs["income_sankey"]["period"]["layout"], "functional-2026-12-30")
        with self.assertRaises(ValueError):
            verify(source.replace(">EBIT funcional<", ">EBIT incorrecto<"))
