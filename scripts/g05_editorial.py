"""G05 presentation. Read the actual identified PDF privately, then attest the final site.

The archived financial review and the new editorial evidence have separate scopes.
Run --inspect against the real private PDF before requesting independent sign-off.
Run --dist last, after all company installers. No PDF is written to Pages.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re

from audit_thesis_standard import load_thesis_framework
from thesis_contract import (Tree, document_nodes, print_inventory, require,
                             schema_digest, series_or_columns, verify_equations)
import thesis_archive
import thesis_sector
from thesis_identity import HANDLE, COVER_STYLE, FIGURE_PRINT_STYLE, identity_layer

ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "research/hims/framework-2026-12-08.3/edition"
CONTRACT = "G05.04/2026-12-16.2"
LINKS = ("6-6", "9-1", "9-5", "9-10-1", "11-4")
LEGACY_HTML = {
    "PLTR": "e67e7f995106930a70f2aec5ab1a45e93473703ad3892f42aa3e2dcc6998798b",
    "RKLB": "50de23390cd6a1619eafdf4fd51d8eb0646628b28b98f3616d257693ad7d7837",
    "ADBE": "0b15354a0b3fd40bb9793eb5cdbc3cfc5f4c3a2bf9811b9bc4df9f6a3ea1a75f",
}
# No issuer-wide exception. Only the exact catalogue entries predating the rule.
ARCHIVED = {
    "META": "e4ddb4ca81e80634feb8eba783507570ffac4b6c2141cede934dceac2f546034",
    "CAT": "89c7bdab53ab444672e2d511cf42fb8b823ed5fb28d71b1bb2201b9a5917a2b0",
    "SYM": "b9a0d3628a3df1db7fceff3c78b4cee6e645a9d0e65ee0e6c3d61b2ae257d66c",
    "NAUT": "4cdde2c78f5ece7f14b330f99eac33c2882830161c8f950c8add3e90b5bcc561"
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode()).hexdigest()


def dependencies(root):
    return {ext: sha(root / ("src/thesis-reader." + ext)) for ext in ("css", "mjs")}


def check_web(ticker, source, root=ROOT):
    frame = load_thesis_framework()
    skin = (PILOT / "index.html").read_text().split("<style>", 1)[1].split("</style>", 1)[0]
    require("<style>" + skin + "</style>" in source, "falta la base editorial de HIMS")
    require(identity_layer(ROOT, ticker, "cover", archived=True).removesuffix("cover") in source
            and COVER_STYLE in source, "identidad de impresión distinta")
    tree = Tree(source).root
    verify_equations(tree)
    require(any(tree.all("math")), "faltan ecuaciones reproducibles")
    nodes = list(tree.all())
    ids = [node.id for node in nodes if node.id]
    require(len(ids) == len(set(ids)), "destinos duplicados")
    links = {a.attrs.get("href", "") for a in tree.all("a")}
    require(all(l[1:] in ids for l in links if l.startswith("#")), "ancla sin destino")
    deps = dependencies(root)
    for ext, tag, attr in (("css", "link", "href"), ("mjs", "script", "src")):
        expected = "../../src/thesis-reader." + ext + "?v=" + deps[ext][:12]
        require(any(el.attrs.get(attr) == expected for el in tree.all(tag)), "lector sin versionar " + ext)
    require(len([n for n in nodes if n.has("review-cover")]) == 1, "portada web")
    covers = [n for n in nodes if n.has("midas-front")]
    require(len(covers) == 1, "falta la portada de impresión común")
    cover = covers[0]
    for name in ("mast", "hero", "metrics", "view", "plot", "focus", "index"):
        require(any(n.has("mf-" + name) for n in cover.all()), "portada incompleta " + name)
    direct = {a.attrs.get("href") for a in cover.all("a")}
    require(all("#sub-"+k in direct for k in LINKS), "destinos de portada")
    chapters = [k for k, _ in frame["sections"]]
    require([el.id for el in tree.all("section") if any(c.tag == "h2" for c in el.children)]
            == chapters, "capítulos y orden")
    require("report-documents" in ids and "source-end" in ids
            and ids.index("report-documents") < ids.index(chapters[0])
            and ids.index("source-end") > ids.index(chapters[-1]), "posición de las fuentes")
    elements = document_nodes(tree, frame)
    keys = [el.attrs["data-mc-key"] for el in elements]
    by_key = dict(zip(keys, elements))
    for k, el in by_key.items():
        kind, token = k.split(":", 1)
        if kind in ("main", "part"):
            target = "sub-" + token.replace(".", "-")
            require((el.tag == "h3" and el.parent.id == target) if kind == "main" else
                    (el.tag == "h4" and el.id == target and "data-mc-part" in el.attrs), "índice " + token)
        if kind == "chart":
            panels = list(el.all("svg")) or [el]
            require(el.tag == "figure" and all(any(n.attrs.get("data-midas-mark") and n.text == HANDLE
                    for n in panel.all()) for panel in panels), "panel sin firma " + token)
        if kind == "table":
            require(el.tag == "table", "tabla ausente " + token)
            fields = [a.text for group in el.all("thead") for a in group.all("th")]
            spec = series_or_columns(frame, k)
            require(len(fields) >= len(spec), "columnas ausentes " + k)
            if token in ("official_exit", "price_reconciliation"):
                require(fields == spec, "columnas reales de 9.5 " + k)
                rows = [tr for group in el.all("tbody") for tr in group.all("tr")]
                require(rows and all(len(list(tr.all("td", "th"))) == len(spec) for tr in rows),
                        "celdas incompletas " + k)
    from midas_sankey import verify as verify_sankeys, VERSION as sankey_version
    sankeys = verify_sankeys(source)
    # When a complete published product/service split exists in the report, a
    # geographic-only input is not an acceptable substitute. Verify amounts
    # as well as labels; the independent reviewer checks source and exclusivity.
    table = by_key["table:sankey_revenue"]
    rows = [[td.text for td in tr.all("td")] for group in table.all("tbody") for tr in group.all("tr")]
    def val(t):
        return float(t.replace(".", "").replace(",", ".").replace("−","-").strip(" %"))
    for name in ("income_sankey", "income_sankey_annual"):
        period = sankeys[name]["period"]
        for dimension in {r[1] for r in rows if len(r)>=6 and r[0]==period["label"]
                          and any(word in r[1].casefold() for word in ("producto","servicio"))}:
            candidates = [r for r in rows if len(r)>=6 and r[0]==period["label"] and r[1]==dimension]
            try:
                amounts = {r[2]:val(r[3]) for r in candidates}
            except ValueError:
                continue
            if len(amounts)==len(candidates) and abs(sum(amounts.values())-period["total"])<.00001:
                actual = {r[0]:r[1] for r in period["origins"]}
                require(actual==amounts, "Sankey: usar desglose económico completo de "+period["label"])
    if ticker=="MSFT":
        annual = sankeys["income_sankey_annual"]["period"]
        base = read(ROOT/"research/msft/2026-12-15/hipotesis.json")["base"]
        require(annual["origins"]==[[n,v] for n,v in zip(("Azure","Microsoft 365 cloud","Resto de productos"),base)],
                "Sankey anual: base por producto FY26 y residual")
    return dict(sankey_template=sankey_version,sankey_inputs=fingerprint(sankeys),web=hashlib.sha256(source.encode()).hexdigest(), reader=deps, positions=len(keys),
                chapters=len(chapters), template=hashlib.sha256(skin.encode()).hexdigest())


def check_columns(lines):
    # The centres of the gutters on A4 are 105 mm from the left. Text begins
    # at 13 mm and at 108 mm. Both sides must show real justified body lines.
    left, right = 13*72/25.4, 108*72/25.4
    width = 89*72/25.4
    for start in (left, right):
        require(any(abs(x-start) <= 2 and abs(end-start-width) <= 4 for x, end in lines),
                "falta prosa justificada a ambos lados del medianil de 6 mm")


def check_pdf(path, ticker, record):
    import fitz
    from thesis_identity import _num, _date
    with fitz.open(str(path)) as doc:
        toc = doc.get_toc()
        first = doc[0]
        labels = [(name, pg) for depth, name, pg in toc if depth == 1]
        require(len(labels) == 14 and labels[0][1] == 2 and "fuentes" in labels[-1][0].lower()
                and all(name.startswith(str(i)+".") for i, (name, _) in enumerate(labels[:-1], 1)),
                "portada de una página, capítulos o fuentes finales")
        links = {e.get("nameddest", ""):int(e.get("page", -1))+1 for e in first.get_links()}
        targets = {}
        for key in LINKS:
            number = key.replace("-", ".")
            entries = [p for _, name, p in toc if name.startswith(number + ". ")]
            require(len(entries)==1 and links.get("sub-"+key)==entries[0], "destino de portada " + number)
            targets[number] = entries[0]
        summary = "".join(first.get_text().split())
        for s in [ticker, _date(record["referenceDate"]), _date(record["targetDate"]),
                  *(_num(record[k]) for k in ("baseTarget","baseCagr","priceFor15","referencePrice"))]:
            require(s in summary, "portada y ficha difieren " + s)
        blocks = {}
        for page in doc:
            number = page.number + 1
            require(abs(page.rect.width-595)<2 and abs(page.rect.height-842)<2, "página fuera de A4")
            lines = [line for b in page.get_text("dict", flags=0)["blocks"] for line in b.get("lines", [])]
            spans = [(s, line["dir"]) for line in lines for s in line["spans"]]
            marks = [s for s, d in spans if s["text"].strip()==HANDLE and abs(d[1]+.5)<.02 and s["size"]>29]
            require(len(marks)==4 and len({(s["bbox"][0]>260, s["bbox"][1]>390) for s in marks})==4,
                    f"marcas de agua p. {number}")
            foot = [(s["text"], s["bbox"][0]) for s, _ in spans if s["bbox"][1]>800]
            require(any(HANDLE in t and x<65 for t, x in foot) and
                    any(f"·{number}/{len(doc)}" in "".join(t.split()) and 245<x<302 for t,x in foot),
                    f"pie y numeración p. {number}")
            require("IDEALAB" in "".join(s["text"].replace(" ", "") for s,_ in spans if s["bbox"][1]<88),
                    f"cabecera p. {number}")
            blocks[number] = [(s["bbox"][0],s["bbox"][2]) for s,d in spans
                              if abs(s["size"]-10)<.12 and abs(d[1])<.01 and s["bbox"][1]<795]
        for (_, start), (_, stop) in zip(labels,labels[1:]):
            check_columns([pair for i in range(start,stop) for pair in blocks[i]])
        return dict(pdf=sha(path), pages=len(doc), anchors=targets, two_column_chapters=len(labels)-1,
                    page_marks=4, verified_folios=len(doc))


def inspect(path, ticker, pdf):
    doc = read(path.parent/"entrega.json")
    result = check_web(ticker, path.read_text())
    result["sector"] = thesis_sector.inspect_market(ROOT, ticker, path.parent, path.read_text(), doc["record"])
    result.update(check_pdf(pdf, ticker, doc["record"]))
    index, data = thesis_archive.audit(ticker, path.read_text())
    result["archive"] = dict(index=index,print=thesis_archive.inspect_pdf(pdf, data))
    require(result["pdf"] == doc["downloads"]["pdf"]["sha256"] and
            result["web"] == doc["report"]["html_sha256"], "huellas y entrega")
    require(FIGURE_PRINT_STYLE in path.read_text(), "falta el estilo de impresión de figuras")
    inventory = print_inventory(ticker, load_thesis_framework(), path, pdf)
    require(inventory["pdf"]["pages"] == result["pages"], "paginación de la extracción")
    result["figure_pages"] = {item["key"]: item["page"] for item in inventory["pdf"]["elements"]
                              if item["key"].startswith("chart:")}
    result["pdf_inventory"] = schema_digest(inventory["pdf"]["elements"])
    return dict(contract=CONTRACT,ticker=ticker,**result)


def check_evidence(ticker, web, seal, record, download, root):
    proof = seal["editorial"]
    require(proof["contract"] == CONTRACT and proof["ticker"] == ticker, "adenda de presentación")
    for key, value in check_web(ticker, web, root).items():
        require(proof[key] == value, "huella o extracción obsoleta " + key)
    require(proof["pdf"] == seal["pdf"] == download["sha256"] == seal["extraction"]["pdf"] and
            proof["web"] == seal["web"] == seal["extraction"]["web"], "binarios distintos de los revisados")
    require(proof["pages"] == proof["verified_folios"] == seal["extraction"]["pages"]
            and proof["two_column_chapters"] == proof["chapters"] == 13 and proof["page_marks"] == 4
            and all(2 <= proof["anchors"][k.replace("-",".")] <= proof["pages"] for k in LINKS),
            "revisión incompleta del impreso")
    # The only edition signed before the full-panel readback was introduced.
    if proof["web"] != "573f2124344a0c430123fb6ec4f13228c590486503a9d97514351ebf2bd264ba":
        pages = proof.get("figure_pages", {})
        require(FIGURE_PRINT_STYLE in web and
                set(pages) == {"chart:" + row[0] for row in load_thesis_framework()["charts"]} and
                all(type(p) is int and 2 <= p <= proof["pages"] for p in pages.values()) and
                proof.get("pdf_inventory") == seal["extraction"]["pdf_inventory"] and
                re.fullmatch("[a-f0-9]{64}", proof.get("pdf_inventory","")),
                "falta el mapa de figuras completas del PDF")
    gates = seal["reviews"]
    require([r["gate"] for r in gates]==["G01","G02","G03","G04","G05"] and
            all(r["status"] in ("PASS","PASS_WITH_RESERVATIONS") and
                re.fullmatch("[0-9a-f]{64}", r["sha256"]) for r in gates), "dictámenes")
    require(proof["independent_review"] == gates[-1]["sha256"] and
            proof["receipt"] == seal["extraction"]["sha256"] and
            proof["independent_review"] != proof["receipt"] and proof["record"]==fingerprint(record),
            "dictamen, extracción o ficha no vinculados")


def registered(reports, files, registry):
    # Union includes new issuers which skip either the catalogue or a reader.
    required = set()
    for symbol in set(reports) | set(files):
        if symbol in ARCHIVED and symbol not in files and fingerprint(reports[symbol]) == ARCHIVED[symbol]:
            continue
        if symbol in LEGACY_HTML and symbol in reports and files.get(symbol)==LEGACY_HTML[symbol]:
            continue
        if (symbol == "HIMS" and files.get(symbol)=="76469614ab489616ca3faa44e33a314c3776dd1ab1d785ba6e7bf58769d68406" and reports.get(symbol,{}).get("reviewedHimsEdition")=="2026-12-12"
                and read(PILOT/"PRINT_REVIEW.json")["pdf"]["sha256"] ==
                "9261cd80cc2b1f9da5d6a888f779e56740e4dc46426ad181aa7407f2d4d5e3d6"):
            # HIMS goes through audit_hims_complete_release and verify_publication.
            continue
        required.add(symbol)
    require(required == set(registry), "ediciones sin adenda o sin instalar " + str(sorted(required ^ set(registry))))
    require(required <= set(files) and required <= set(reports), "faltan informe o registro")


def check_release(dist):
    registry = read(ROOT/"docs/G05_EDITIONS.json")
    catalogue = read(dist/"data/thesis-reports.json")["reports"]
    reports = {r["ticker"]:r for r in catalogue}
    require(len(reports) == len(catalogue), "ediciones duplicadas")
    records = {r["ticker"]:r for r in read(dist/"data/public-theses.json")["records"]}
    files = {f.parent.name:sha(f) for f in (dist/"reports").glob("*/index.html")}
    registered(reports, files, registry)
    # The former DUOL preview may only redirect to the reviewed edition.
    redirects = {f.relative_to(dist).as_posix():sha(f)
                 for f in (dist/"revision").rglob("*") if f.is_file()}
    require("DUOL" in registry and redirects == {
        "revision/DUOL/index.html": "d2ffcfd78773543ee75685524c80a3670bbcfea2cbb94bb7213c86b5964bcaeb"
    }, "enlace histórico o copia provisional sin revisar")
    for ticker, locator in registry.items():
        path = ROOT/locator["path"]
        require(path.resolve().is_relative_to((ROOT/"research").resolve()) and sha(path)==locator["sha256"],
                "registro de revisión " + ticker)
        seal = read(path)
        doc = read(path.parent/"entrega.json")
        article = (dist/"reports"/ticker/"index.html").read_text()
        reviewed = article
        expected = dict(doc["report"],publication_gate="approved")
        require(expected["html_sha256"] == seal["web"], "original sin vincular")
        historical = thesis_archive.frozen(ticker,locator["sha256"],files[ticker])
        if historical and ticker in ("MSFT", "META"):
            # The sealed print evidence still refers to the original. Independently
            # pin the complete served page and only permit the exact archive splice.
            if ticker == "META":
                from package_meta import web_edition
            else:
                from package_msft import web_edition
            reviewed = (path.parent/"index.html").read_text()
            require(article == web_edition(reviewed,read(dist/"data/public-theses.json")),
                    "cambio fuera del archivo documental de " + ticker)
            expected["html_sha256"] = locator["archive_web_sha256"]
            require(check_web(ticker,article,dist)["web"] == expected["html_sha256"],
                    "archivo documental sin verificar")
        require(reports[ticker] == expected,
                "texto de catálogo alterado tras la revisión")
        require(files[ticker]==reports[ticker]["html_sha256"]
                and reports[ticker]["version"]==seal["version"] and records[ticker]==doc["record"], "ficha instalada")
        require(seal["files"]["entrega.json"]==sha(path.parent/"entrega.json"), "expediente")
        module = (dist/"src/thesis-report.mjs").read_text()
        match = re.search(r'^ "' + re.escape(ticker) + r'":(\{.*\}),?$', module, re.M)
        require(match and json.loads(match[1]) == doc["downloads"], "destinos del lector")
        require(all(item["id"] in article for item in doc["downloads"].values()), "enlaces finales")
        check_evidence(ticker,reviewed,seal,records[ticker],doc["downloads"]["pdf"],dist)
        from thesis_growth import check_growth
        check_growth(path, ticker, dist, seal, records[ticker])
        status = thesis_sector.edition(ROOT, ticker, path, dist/"reports"/ticker, reviewed, records[ticker])
        print("G02.02 · mercado y ventas", ticker, status)
        from g05_reader import render_checks
        archive = None if historical else thesis_archive.verify(ticker,article,seal)
        render_checks(dist, ticker, archive=archive)
        if historical:
            print("Archivo documental histórico sin nueva homologación", ticker)
        print("G05.04 · edición y lector verificados", ticker, files[ticker])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--inspect", type=Path, help="HTML del candidato antes de solicitar el dictamen")
    group.add_argument("--dist", type=Path, help="Entrega final de Pages")
    ap.add_argument("--ticker")
    ap.add_argument("--pdf", type=Path)
    opt = ap.parse_args()
    if opt.dist:
        check_release(opt.dist)
    else:
        print(json.dumps(inspect(opt.inspect, opt.ticker, opt.pdf),ensure_ascii=False,indent=2))
