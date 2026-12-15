#!/usr/bin/env python3
"""Verify and package the independently reviewed HIMS master edition."""
import argparse
import os
import tempfile
import hashlib
from functools import lru_cache
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess

from audit_thesis_standard import Audit, validate_direction_review, LEXICAL_MASKS, NUMBER_RE, valuation_snapshot
from private_disclosure import configured_terms, contains_private_term

EDITION = "research/hims/framework-2026-12-08.3/edition"
INDEX = EDITION + "/EDITION_FILES.json"
REVIEW = EDITION + "/INDEPENDENT_REVIEW.json"
VERDICTS = EDITION + "/DICTAMENES_HIMS.md"
PRINT_REVIEW = EDITION + "/PRINT_REVIEW.json"
VERSION = "2026-12-12"
URL = "https://idealab2026.github.io/laboratorio-cuantitativo/reports/HIMS"
DOCUMENTS = {
    "html": "index.html",
    "pdf": "HIMS-portal-local.pdf",
    "numeric_registry": "evidence/TRAZABILIDAD_NUMERICA_HIMS.json",
    "evidence_index": "evidence/INDICE_TRAZABILIDAD.json",
    "figures": "evidence/FIGURES.json",
}
SAFE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*(?:/[A-Za-z0-9][A-Za-z0-9_.-]*)*")
PRIVATE = re.compile(
    r"file://|/Users/|\bpersonal_[a-z0-9_]+|"
    r"-----BEGIN [^-]+PRIVATE KEY-----|github_pat_[A-Za-z0-9_]{20,}|ghp_[A-Za-z0-9]{30,}",
    re.I,
)

def require(condition, label):
    if not condition:
        raise ValueError(label)

def json_file(path):
    return json.loads(path.read_text(encoding="utf-8"))

def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def numeric_coverage_digest(positions):
    ordered = [[line, column, positions[line, column]] for line, column in sorted(positions)]
    raw = json.dumps(ordered, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()

def assets(root):
    """Provide a closed, path-limited allowlist for the repository audit."""
    doc = json_file(root / INDEX)
    require(doc.get("schema") == "midas_hims_reviewed_asset_index_v1"
            and doc.get("ticker") == "HIMS" and doc.get("version") == VERSION
            and doc.get("documents") == DOCUMENTS, "Unknown HIMS edition asset inventory")
    files = doc["files"]
    require(isinstance(files, dict) and set(DOCUMENTS.values()) <= set(files), "Incomplete HIMS master edition")
    for name in files:
        require(SAFE_NAME.fullmatch(name) and (
            name in ("index.html", "HIMS-portal-local.pdf") or name.startswith("evidence/")
            and PurePosixPath(name).suffix in {".json", ".csv", ".md", ".py", ".mjs", ".svg"}
        ), "Unapproved path in HIMS asset inventory: " + name)
    return doc, {EDITION + "/" + name for name in files if name != DOCUMENTS["pdf"]} | {INDEX, REVIEW, VERDICTS, PRINT_REVIEW}

def pointer(data, selector):
    for part in selector.split("/")[1:]:
        key = part.replace("~1", "/").replace("~0", "~")
        data = data[int(key)] if isinstance(data, list) else data[key]
    return data

def download_inventory(root):
    # The canonical renderer owns the links for both the catalogue and HIMS.
    source = "import {THESIS_DOWNLOADS} from './src/thesis-report.mjs'; console.log(JSON.stringify(THESIS_DOWNLOADS));"
    result = subprocess.run(["node", "--input-type=module", "-e", source], cwd=root,
                            check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


DIRECTION_TABLES = ('direction_verdict', 'direction_effect', 'official_exit', 'price_reconciliation')
ECONOMIC_EXHIBITS = DIRECTION_TABLES + ('direction_path', 'operating_scale', 'operating_conversion', 'operating_market', 'credibility_sales', 'credibility_profit', 'guide_link', 'operating_path', 'margin_drivers', 'earnings_bridge', 'funding_path', 'operating_kpis', 'operating_ltm', 'terminal_evidence', 'terminal_path', 'value_bridge', 'plan_test', 'gross_evidence', 'goal_landing', 'cost_path', 'plan_refutation')


def current_exhibit(group,key):
    # The archived drivers chart uses a separate figure anchor and shares the
    # name of the new valuation table. Keep the two namespaces distinct.
    return key in ECONOMIC_EXHIBITS and (key!="operating_kpis" or group=="tables")


def reviewed_print(root):
    """The screen master remains sealed. G05 binds its revised print derivative."""
    from build_thesis_pdfs import reader_print_html

    receipt = json_file(root / PRINT_REVIEW)
    old = json_file(root / INDEX)["files"][DOCUMENTS["pdf"]]
    require(receipt["schema"] == "midas_thesis_print_v1" and receipt["ticker"] == "HIMS"
            and receipt["gate"] == "G05" and receipt["status"] in {"approved", "approved_with_exceptions"}
            and receipt["independent_review_sha256"] != receipt["pdf"]["sha256"]
            and re.fullmatch(r"[a-f0-9]{64}", receipt["independent_review_sha256"]),
            "Missing G05 decision for the current print layout")
    master = (root / EDITION / DOCUMENTS["html"]).read_text(encoding="utf-8")
    require(receipt["base_inventory_sha256"] == digest(root / INDEX)
            and receipt["previous_pdf_sha256"] == old["sha256"]
            and receipt["print_html_sha256"] == hashlib.sha256(reader_print_html(root, master).encode()).hexdigest(),
            "Print source or reader no longer matches the reviewed layout")
    expected = receipt["pdf"]
    record = download_inventory(root)["HIMS"]["pdf"]
    require(all(record.get(k) == expected[k] for k in ("bytes", "sha256")),
            "HIMS Drive receipt does not identify the independently reviewed PDF")
    require(receipt["columns"] == 2 and receipt["pestel"] == 6 and expected["pages"] > 0,
            "Incomplete print coverage")
    from thesis_identity import HANDLE
    design = receipt.get("executive", {})
    require(design.get("account") == HANDLE and design.get("page_marks") == 4*expected["pages"]
            and design.get("page_marks_per_sheet")==4
            and design.get("header_logos")==design.get("footer_marks")==expected["pages"]
            and design.get("cover") == 1 and design.get("svg_panels")==58
            and design.get("bar_groups")==5 and design.get("chart_marks")==64
            and all(design.get("cover_anchors",{}).get(k)==receipt["subsections"]["sub-"+k]
                    for k in ("6-6","9-1","9-5","11-4")),
            "Missing executive page, chart marks or current page references")
    coverage = json_file(root / REVIEW)["framework_coverage"]
    subs = {"sub-%d-%d" % (i, j) for i, section in enumerate(coverage["sections"], 1)
            for j in range(1, len(coverage["subsections"][section])+1)}
    require(len(subs) == 99 and set(receipt["subsections"]) == subs
            and all(1 <= n <= expected["pages"] for n in receipt["subsections"].values()),
            "Missing print destinations")
    for group in ("charts", "tables"):
        require({item["id"] for item in coverage[group]} == set(receipt[group])
                and all(1 <= n <= expected["pages"] for n in receipt[group].values()),
                "Unverified print locations for " + group)
    supplements = {"sales_cash_ltm","cash_multiple_ltm","cash_price_divergence",
                   "cash_market_history","cash_exit_sensitivity","archive"}
    supplements.update(ECONOMIC_EXHIBITS)
    require(set(receipt.get("supplement", {})) == supplements
            and all(1 <= n <= expected["pages"] for n in receipt["supplement"].values())
            and receipt["supplement"]["archive"] > max(receipt["subsections"].values()),
            "Missing cash analysis or final source appendix")
    return receipt


def private_pdf(root, directory):
    """Use the verified download locally and print a fresh, disposable proof in CI."""
    from build_thesis_pdfs import print_standalone_thesis
    edition = root / EDITION
    expected = reviewed_print(root)["pdf"]
    require(not (edition / DOCUMENTS["pdf"]).exists(), "Do not put the private download in the repository")
    supplied = os.environ.get("MIDAS_HIMS_PRIVATE_PDF")
    if supplied:
        pdf = Path(supplied)
        require(pdf.is_file() and pdf.stat().st_size == expected["bytes"] and digest(pdf) == expected["sha256"],
                "HIMS local PDF differs from the reviewed private edition")
        return pdf
    return print_standalone_thesis(root, edition / DOCUMENTS["html"], directory / "proof.pdf")


def verify_pestel(root, pdf):
    """Check all six explanations, not just titles or isolated keywords."""
    import unicodedata
    def compact(value):
        return re.sub(r"[\s\u00ad‐‑-]", "", unicodedata.normalize("NFKC", value).casefold())

    command = "import {explanations} from './src/thesis-reader.mjs'; console.log(JSON.stringify(explanations))"
    notes = json.loads(subprocess.run(["node", "--input-type=module", "-e", command],
                                      cwd=root, check=True, text=True, capture_output=True).stdout)
    if shutil.which("pdftotext"):
        raw = subprocess.run(["pdftotext", "-raw", str(pdf), "-"], check=True,
                             text=True, capture_output=True).stdout
    else:
        from pypdf import PdfReader
        raw = "\n".join(p.extract_text() for p in PdfReader(pdf).pages)
    text = compact(raw)
    require(len(notes) == 6 and len({n[0] for n in notes}) == 6
            and text.count(compact("Guía de lectura")) == 6
            and compact("Solo en la web") not in text, "Missing shared PESTEL reading notes")
    position = 0
    for i, (title, mechanism, impact, indicator, *_) in enumerate(notes, 1):
        for phrase in (f"3.{i}. PESTEL", title, mechanism, impact, "Qué vigilar", indicator):
            key = compact(phrase)
            start = text.find(key, position)
            require(key and start >= 0, f"Missing or incomplete PESTEL discussion in 3.{i}")
            position = start + len(key)



def sheet_url(item):
    return "https://docs.google.com/spreadsheets/d/" + item["id"] + "/edit#gid=" + str(item["gid"])


def delivery(root, dist, catalogue, index):
    downloads = download_inventory(root)
    records = {row["ticker"] for row in catalogue["records"]}
    full = {row["ticker"] for row in json_file(dist / "data/thesis-reports.json")["reports"]}
    pending_documentary = {"RKLB", "DUOL"}
    require(pending_documentary <= records, "Missing pending documentary issuers")
    require(all(row.get("recordedPrice") is None and row.get("baseCagr") is None
                for row in catalogue["records"] if row["ticker"] in pending_documentary),
            "Pending documentary issuer has an unreviewed price or valuation")
    require(set(downloads) == records - pending_documentary, "Missing or unexpected Drive receipts")
    seen = set()
    for symbol in downloads:
        expected = {"pdf", "sheets"} if symbol == "HIMS" else {"pdf", "xlsx"} if symbol in full else {"pdf"}
        require(set(downloads[symbol]) == expected, "Incomplete delivery for " + symbol)
        for kind, receipt in downloads[symbol].items():
            if kind == "sheets":
                require(receipt.get("mime") == "application/vnd.google-apps.spreadsheet"
                        and re.fullmatch(r"[a-zA-Z0-9_-]{20,100}", receipt["id"])
                        and type(receipt.get("gid")) is int and receipt["gid"] >= 0
                        and receipt["id"] not in seen, "Not a distinct native Google Sheet")
                seen.add(receipt["id"])
                continue
            require(re.fullmatch(r"[a-zA-Z0-9_-]{20,100}", receipt["id"])
                    and receipt["id"] not in seen and receipt["bytes"] > 1000
                    and re.fullmatch(r"[a-f0-9]{64}", receipt["sha256"]), "Invalid or duplicate Drive receipt")
            seen.add(receipt["id"])
    files = downloads["HIMS"]
    urls = {"pdf": "https://drive.google.com/file/d/" + files["pdf"]["id"] + "/view",
            "sheets": sheet_url(files["sheets"])}
    article = dist / "reports/HIMS/index.html"
    content = article.read_bytes()
    marker = b'<p class="edition-links">'
    require(content.count(marker) == 1, "HIMS screen-only navigation missing")
    labels = {"pdf":"PDF privado", "sheets":"Valoración en Google Sheets · privada"}
    controls = "".join(
        f'<a data-private-file="{key}" href="{urls[key]}" target="_blank" rel="noopener noreferrer">{label} ↗</a> '
        for key,label in labels.items()
    ) + '<a href="../../index.html?view=method#valoracion">Cómo se calcula</a> '
    controls += ('<a href="#sub-9-5">Cambio de valoración</a> '
                 '<a href="#sub-10-4">Modelo vigente · 9.4.5</a> '
                 '<span style="flex-basis:100%">Expediente de la edición original</span> ')
    insertion = controls.encode("utf-8")
    # Screen reader and commentary are versioned separately from the reviewed edition.
    reader = {ext: digest(root / ("src/thesis-reader." + ext)) for ext in ("css", "mjs")}
    enhancement = (f'<link rel="stylesheet" href="../../src/thesis-reader.css?v={reader["css"][:12]}">'
                   f'<script type="module" src="../../src/thesis-reader.mjs?v={reader["mjs"][:12]}"></script>').encode()
    cover = b'<header class="review-cover">'
    require(content.count(cover) == 1, "Missing reviewed cover")
    from build_thesis_pdfs import standalone_html
    from thesis_identity import apply_thesis_identity
    expanded = apply_thesis_identity(root, "HIMS", standalone_html(root,content.decode("utf8")), printing=False).encode("utf8")
    article.write_bytes(expanded.replace(marker, marker + insertion, 1).replace(cover, enhancement + cover, 1))
    served = article.read_bytes()
    require(served.count(insertion) == served.count(enhancement) == 1
            and served.replace(insertion, b"", 1).replace(enhancement, b"", 1) == expanded
            and hashlib.sha256(content).hexdigest() == index["files"]["index.html"]["sha256"],
            "Delivery altered the reviewed article")
    return {"pdf": urls["pdf"], "sheets": urls["sheets"],
            "html_sha256": digest(article), "reviewed_html_sha256": digest(root / EDITION / "index.html"),
            "navigation_sha256": hashlib.sha256(insertion).hexdigest(),
            "reader_sha256": reader,
            "delivery_change": "The signed edition and its 2026-12-14.2 operating and valuation update share the same screen and print calculations."}



def validate(root, catalogue):
    index, _ = assets(root)
    base = root / EDITION
    terms = configured_terms()
    for name, metadata in index["files"].items():
        if name == DOCUMENTS["pdf"]:
            continue  # verified separately by private_pdf()
        path = base / name
        require(path.resolve().is_relative_to(base.resolve()) and not path.is_symlink(),
                "Out-of-scope HIMS asset: " + name)
        require(path.is_file() and path.stat().st_size == metadata["bytes"]
                and digest(path) == metadata["sha256"], "HIMS asset digest mismatch: " + name)
        if path.suffix != ".pdf":
            text = path.read_text(encoding="utf-8")
            require(not PRIVATE.search(text) and not contains_private_term(text, terms),
                    "Private text in HIMS asset: " + name)
    source_path = base / "evidence/HIMS.md"
    source_hash = digest(source_path)
    registry_path = base / DOCUMENTS["numeric_registry"]
    registry_hash = digest(registry_path)
    require(source_hash == index["source_sha256"] and registry_hash == index["numeric_registry_sha256"],
            "HIMS source or numeric register digest mismatch")
    evidence = json_file(base / DOCUMENTS["evidence_index"])
    registry = json_file(registry_path)
    require(evidence["source_sha256"] == registry["source_sha256"] == source_hash
            and evidence["registry_sha256"] == registry_hash and evidence["unresolved"] == 0
            and registry["unbound"] == [], "Unresolved or mismatched HIMS numeric evidence")
    sources = {}
    for item in evidence["evidence_files"]:
        path = item["path"]
        require(path in index["files"] and item["sha256"] == index["files"][path]["sha256"]
                and item["source_name"] not in sources
                and item["url"].startswith(URL + "/evidence/"), "Unlisted HIMS workpaper")
        sources[item["source_name"]] = base / path

    @lru_cache(maxsize=None)
    def evidence_json(name):
        return json_file(sources[name])

    source = source_path.read_text(encoding="utf-8")
    expected = {}
    for n, line in enumerate(source.splitlines(), 1):
        for mask in LEXICAL_MASKS:
            line = mask.sub(lambda match: " " * len(match.group()), line)
        for token in NUMBER_RE.finditer(line):
            expected[n, token.start() + 1] = token.group().strip()
    actual = {}
    for key in ("numbers", "metadata_contexts"):
        for row in registry[key]:
            loc = (row["line"], row["column"])
            require(loc not in actual, "Duplicated HIMS occurrence")
            actual[loc] = row["token"]
            if key == "metadata_contexts":
                require(row.get("metadata") and row.get("context"), "HIMS metadata lacks its context")
                continue
            require(bool(row["evidence"]), "HIMS occurrence lacks evidence")
            for proof in row["evidence"]:
                for field in ("file", "source_file", "inputs_file", "fcf_source"):
                    name = proof.get(field)
                    if not isinstance(name, str):
                        continue
                    workpaper, _, fragment = name.partition("#")
                    require(workpaper in sources, "HIMS source closure failed: " + workpaper)
                    if fragment.startswith("/") and sources[workpaper].suffix == ".json":
                        pointer(evidence_json(workpaper), fragment)
                filename = proof.get("file", "")
                selector = proof.get("selector", "")
                if isinstance(selector, str) and selector.startswith("/") and filename.endswith(".json"):
                    pointer(evidence_json(filename), selector)
    require(expected == actual and len(expected) == evidence["positions"]
            and len(registry["numbers"]) == evidence["evidence_linked"]
            and len(registry["metadata_contexts"]) == evidence["structural_context"],
            "HIMS occurrence coverage differs from the signed source")

    review = json_file(root / REVIEW)
    require(review.get("approval_asset_index_sha256") == digest(root / INDEX)
            and review.get("source_sha256") == source_hash
            and review.get("numeric_registry_sha256") == registry_hash
            and review.get("publication_scope") == "HIMS", "Gates do not identify these HIMS assets")
    require(review.get("model_manifest", {}).get("path") == INDEX, "HIMS model and evidence seal missing")
    # The master prints ordered subsection numbers. The framework stores
    # their titles without numbering; compare those titles after checking the sequence.
    chapter = subsection = 0
    for line in source.splitlines():
        if heading := re.match(r"^## (\d+)\. ", line):
            chapter += 1
            subsection = 0
            require(int(heading[1]) == chapter, "HIMS chapter numbering is out of order")
        if line.startswith("### "):
            subsection += 1
            require(line.startswith(f"### {chapter}.{subsection}. "), "HIMS subsection numbering is out of order")
    framework_source = re.sub(r"(?m)^(### )\d+\.\d+\. ", r"\1", source)
    class SealedMasterAudit(Audit):
        @staticmethod
        def framework():
            # The signed master is audited against its exact frozen catalogue.
            # The new, separately reviewed supplement travels with every delivery.
            from audit_thesis_standard import load_thesis_framework
            from thesis_contract import hims_bindings,previous_catalogue
            base = previous_catalogue(load_thesis_framework(),hims_bindings(root))
            base["version"] = "2026-12-11.1"
            for group in ("charts","tables"):
                base[group] = [row for row in base[group] if not current_exhibit(group,row[0]) and row[0] not in
                               ('sales_cash_ltm', 'cash_multiple_ltm', 'cash_price_divergence', 'cash_market_history', 'cash_exit_sensitivity')]
            # Reconstruct the frozen 2026-12-11.1 caption for this digest only.
            prior = next(row for row in base["tables"] if row[0]=="multiple_valuation")
            require(prior[2] == "Puente al accionista y valoración por múltiplos", "Unexpected bridge label")
            prior[2] = "Puente IDC y valoración por múltiplos"
            require(hashlib.sha256(json.dumps(base,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
                    == "c8897ecb9ffc72d28c499159e3f212057538ad76977787809cd960bf520557ed",
                    "The historical HIMS framework has changed")
            return base
    audit = SealedMasterAudit(root)
    audit.framework_content("HIMS", {
        "source_text": framework_source, "section_layout": review.get("section_layout"),
        "framework_version": index["header"]["framework_version"],
    })
    audit.quality("HIMS", source, review, registry_hash, numeric_coverage_digest(expected), registry["numbers"])
    require(not audit.errors, "\n".join(audit.errors))
    for gate in review["gates"]:
        require(gate.get("reviewed_source_sha256") == source_hash
                and gate.get("reviewed_asset_index_sha256") == review["approval_asset_index_sha256"],
                "Gate evidence does not bind to this HIMS edition: " + gate["id"])
    require(all(index["valuation"].get(key) == value for key, value in valuation_snapshot(catalogue).items()
                if key != "currency") and catalogue["currency"] == "USD",
            "HIMS public valuation differs from the reviewed catalogue")

    with tempfile.TemporaryDirectory(prefix="midas-private-proof-") as directory:
        pdf = private_pdf(root, Path(directory))
        verify_pestel(root, pdf)
        if shutil.which("pdftotext"):
            from thesis_identity import HANDLE
            pages = subprocess.check_output(["pdftotext","-raw",str(pdf),"-"], text=True).rstrip("\f").split("\f")
            counts = ["".join(page.split()).count(HANDLE) for page in pages]
            require("MC_PANEL_MISMATCH" not in "".join(pages) and "205,072965" not in "".join(pages)
                    and "204,791986" in "".join(pages), "Unreconciled or obsolete print panel")
            sensitivity="".join("".join(page.split()) for page in pages)
            anchors=[sensitivity.index("9.10."+str(i)+".") for i in range(1,8)]
            require(anchors==sorted(anchors) and "62,72" in sensitivity[anchors[0]:anchors[1]]
                    and "32,81" in sensitivity[anchors[0]:anchors[1]],"PDF sensitivity section incomplete")
            require(len(pages)>1 and counts[0]==6 and min(counts)>=5
                    and sum(counts)-5*len(pages)==64, "HIMS PDF watermark coverage failed")
            for number, page in enumerate(pages, 1):
                compact = "".join(page.split())
                footer = f"MIDAS·{number}/{len(pages)}" + HANDLE
                header = "IDEALABMIDAS/HIMS" if number>1 else ""
                require(compact.startswith(header+footer) and "IDEALAB" in compact[:55]
                        and compact.endswith(HANDLE*4), f"Missing page identity on p. {number}")
            require(all(label in "".join(pages[0].split()) for label in
                        ("Esperarevidencia","32,01","15,75","16,32","Plandeladirectiva","62,72","32,81","31/12/2031")),
                    "Executive summary and current valuation disagree")

        if shutil.which("pdftotext"):
            pdf_text = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], check=True,
                                      capture_output=True, text=True).stdout
            pdf_links = subprocess.run(["pdfinfo", "-url", str(pdf)], check=True,
                                       capture_output=True, text=True).stdout
        else:
            from pypdf import PdfReader
            reader = PdfReader(pdf)
            pdf_text = "\n".join(page.extract_text() for page in reader.pages)
            pdf_links = "\n".join(
                str(annotation.get_object().get("/A", {}).get("/URI", ""))
                for page in reader.pages for annotation in page.get("/Annots", ())
            )
    require("Hims & Hers Health" in pdf_text and "Sankey" in pdf_text
            and not PRIVATE.search(pdf_text) and not contains_private_term(pdf_text, terms),
            "HIMS PDF content or privacy check failed")
    require(not PRIVATE.search(pdf_links) and not contains_private_term(pdf_links, terms),
            "HIMS PDF link privacy check failed")
    for name in (REVIEW, VERDICTS, PRINT_REVIEW):
        text = (root / name).read_text(encoding="utf-8")
        require(not PRIVATE.search(text) and not contains_private_term(text, terms),
                "Private content in HIMS independent review")
    return index, review

def selection_catalogue(root, catalogue):
    """Apply the audited delta only after the two signed historical editions pass."""
    reviews = json_file(root / "docs/THESIS_94_REVIEWS.json")
    require(reviews.get("selector_sha256") == digest(root / "src/thesis-choice.mjs"),
            "The reviewed selection policy changed")
    # Only the approved company migrates. Validate the unaffected catalogue against
    # the previous published snapshot and replay just the retained display fields.
    require(reviews.get("active") == ["HIMS"] and reviews.get("version") == "2026-12-14.2"
            and reviews["engine_sha256"] == digest(root / "src/thesis-economics.mjs"),
            "Missing approval for the operating engine")
    frozen = reviews["retained"]
    records = {row["ticker"]: row for row in catalogue["records"]}
    require(set(frozen) == set(reviews["reports"]) - {"HIMS"}, "Missing retained release")
    for key, old in frozen.items():
        require(old["version"] == "2026-12-13.2"
                and set(old["patch"]).issubset({"baseCagr","baseTarget","priceFor15","valuationStatus","summary","briefComment"}),
                "Retained release not scoped")
        records[key].update(old["patch"])
        for obj, field in [(records[key],"record"),(reviews["reports"][key],"receipt")]:
            raw=json.dumps(obj, ensure_ascii=False, sort_keys=True).encode()
            require(hashlib.sha256(raw).hexdigest()==old[field], "Historical release changed for "+key)
    js = """
import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {series94,reviseRecord94,renderCashReview,review94} from "./src/thesis-cash.mjs";
import {verifyPublicTheses} from "./src/public-theses.mjs";
const cat=JSON.parse(readFileSync(0,"utf8"));
cat.records=cat.records.map(r=>r.ticker==="HIMS"?reviseRecord94(r):r);
verifyPublicTheses(cat);
const digest=s=>createHash("sha256").update(s).digest("hex");
const decisions=[["HIMS",series94.HIMS]].map(([k,d])=>[k,{
  price:review94(d).scenarios[0].price,
  section:digest(renderCashReview(k,k==="HIMS")),
  inputs:digest(JSON.stringify(d))
}]);
console.log(JSON.stringify({cat,decisions:Object.fromEntries(decisions)}));
"""
    result = json.loads(subprocess.run(["node", "--input-type=module", "-e", js], cwd=root,
                        input=json.dumps(catalogue), text=True, capture_output=True, check=True).stdout)
    records = {row["ticker"]: row for row in result["cat"]["records"]}
    inventory = download_inventory(root)
    require(set(result["decisions"]) == {"HIMS"} and not (set(result["decisions"]) & set(frozen)), "Missing 9.4 decision")
    for ticker in frozen:
        old=reviews["reports"][ticker]
        require(all(inventory[ticker][ext]["sha256"]==old[ext+"_sha256"] for ext in ("pdf","xlsx"))
                and all(re.fullmatch(r"[a-f0-9]{64}",old["gate_receipts"][f"G0{i}"]) for i in range(1,6)),
                "Unverified previous edition "+ticker)
    for ticker, outcome in result["decisions"].items():
        revision = reviews["reports"][ticker]
        require(outcome["section"] == revision["section_sha256"]
                and outcome["inputs"] == revision["series_sha256"]
                and outcome["price"] == revision["price_usd"]
                and inventory[ticker]["pdf"]["sha256"] == revision["pdf_sha256"]
                and revision["direction_review"]["native"]["destination"]
                == hashlib.sha256(sheet_url(inventory[ticker]["sheets"]).encode()).hexdigest()
                and all(re.fullmatch(r"[a-f0-9]{64}",revision["gate_receipts"][f"G0{i}"]) for i in range(1,6)),
                "Unverified economic revision for " + ticker)
        record = records[ticker]
        if record.get("valuationPresentation") == "historical_under_review":
            require(revision["scope"] == "conditional_only", "Historical review promoted silently")
        else:
            require(abs(record["baseTarget"] - outcome["price"]) < .005, "Catalogue mismatch for "+ticker)
    return result["cat"]


def package(root, dist):
    catalogue_file = dist / "data/public-theses.json"
    catalogue = json_file(catalogue_file)
    hims = next(row for row in catalogue["records"] if row["ticker"] == "HIMS")
    index, review = validate(root, hims)
    reports = dist / "reports"
    for name in index["files"]:
        if name == DOCUMENTS["pdf"]:
            continue
        src = root / EDITION / name
        dst = reports / "HIMS" / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        require(digest(dst) == index["files"][name]["sha256"], "Packaged HIMS checksum mismatch")
    printed = reviewed_print(root)
    delta = json_file(root / "docs/THESIS_94_REVIEWS.json")["reports"]["HIMS"]
    require(delta["locations"] == printed["supplement"]
            and delta["independent_review_sha256"] == printed["independent_review_sha256"]
            and delta["pdf_sha256"] == printed["pdf"]["sha256"]
            and delta["direction_review"]["native"]["destination"] == hashlib.sha256(
                sheet_url(download_inventory(root)["HIMS"]["sheets"]).encode()).hexdigest(),
            "G05 bindings for the HIMS cash extension changed")
    require(delta["version"]=="2026-12-14.2" and len(set(delta["gate_receipts"].values()))==5
            and delta["gate_receipts"]["G05"]==printed["independent_review_sha256"]
            and all(delta["operating_checks"][key] for key in ("guidance","customers","costs","plan","terminal","limits","prior_independence","workbook"))
            and set(delta["gate_findings"])==set(delta["gate_receipts"]),
            "Incomplete operational review")
    require(delta["method_map_sha256"]==digest(root/"src/thesis-algorithm.mjs"),
            "The reviewed valuation diagram has changed")
    validate_direction_review(delta["direction_review"])
    # The prior binary replay remains a historical regression, never a native acceptance test.
    cache=delta["operating_checks"]["cache_types"]
    require(cache["replayed"] and cache["errors"]==0 and
            cache["formulas"]==delta["operating_checks"]["workbook"]["formulas"] and
            all(cache["sheet13"][addr]=="str" for addr in ("D85","D88","D89","D90")),
            "Unverified workbook replay or Excel result types")
    checks = delta["operating_checks"]
    mandate = checks["mandate"]
    require(mandate["goals"] == {"sales":6500,"adjusted":1300}
            and all(abs(mandate["observed"][k]-goal-sum(x["amount"] for x in mandate["movements"] if x["metric"]==k))<1e-6
                    for k,goal in mandate["goals"].items())
            and all(all(x.get(tag) for tag in ("support","challenge","review")) for x in mandate["movements"]),
            "Unexplained deviation from management objectives")
    require(all(checks["funding_guards"]["100"]["14"].get("B"+str(n))=="Sin fondos"
                for n in (1110,1126,1131,1132,1133,1309,1313,1332,1354,1373)),
            "Budget exhaustion missing from the downside")
    for limit, letters in (("50", "BC"), ("0", "BCDE")):
        guarded = delta["operating_checks"]["funding_guards"][limit]
        for sheet, cells in {"5": ("F39", "K39"), "8": ("E66", "E67"),
                             "13": ("D84","E84","F84","G84","C220","D220","E220","I220","J235","K235"),
                             "14": tuple(col+str(n) for col in letters for n in
                                         (1110,1126,1131,1132,1133,1309,1313,1332,1354,1373))}.items():
            require(all(guarded[sheet].get(cell) == "Sin fondos" for cell in cells),
                    "Continuity requires sufficient funds in every affected worksheet")
            if limit=="0":
                require(all(checks["ineligible"][sheet].get(cell)=="Revisar plan" for cell in cells),
                        "Invalid history must suspend the valuation")
    require(delta["renderer_sha256"] == digest(root/"scripts/hims_current.mjs"),
            "The reviewed HIMS exhibits have changed")
    for test in ("guidance","customers","costs","credibility","prior_independence","execution_up",
                 "unit_up","unit_down","sales_up","sales_down","earnings_up","earnings_down","volume_slow","volume_flat"):
        change=delta["operating_checks"][test]
        require(len(change["xlsx"])==4 and all(abs(change["finish"]-x)<1e-8 for x in change["xlsx"])
                and abs(change["start"]-delta["price_usd"])<1e-8
                and (abs(change["finish"]-change["start"])<1e-8)==(test=="prior_independence"),
                "Broken operating input link to the spreadsheet: "+test)
    public = dict(review, print_review=printed, cash_review=delta, released_artifact={
        "publication_status": "five_independent_gates",
        "html": URL + "/index.html",
        **delivery(root, dist, catalogue, index),
        "registry": URL + "/" + DOCUMENTS["numeric_registry"],
        "asset_index": URL + "/EDITION_FILES.json",
        "evidence_index": URL + "/" + DOCUMENTS["evidence_index"],
        "pdf_sha256": printed["pdf"]["sha256"],
        "pdf_pages": printed["pdf"]["pages"],
        "print_receipt_sha256": digest(root / PRINT_REVIEW),
    })
    # Only update the page references of the delivered copy. Never edit
    # the historical reviewer record or its sealed base inventory.
    for group in ("charts", "tables"):
        for item in public["framework_coverage"][group]:
            number = printed[group][item["id"]]
            item["pdf_locator"] = "Página " + str(number) + " · " + item["pdf_locator"].split(" · ", 1)[-1]
    shutil.copyfile(root / INDEX, reports / "HIMS/EDITION_FILES.json")
    shutil.copyfile(root / VERDICTS, reports / "HIMS/DICTAMENES_HIMS.md")
    canonical_path = dist / "data/thesis-reports.json"
    canonical = json_file(canonical_path)
    rows = canonical["reports"]
    require(sum(row["ticker"] == "HIMS" for row in rows) == 1, "Previous HIMS report is not unique")
    source = (root / EDITION / "evidence/HIMS.md").read_text(encoding="utf-8")
    master = {
        "ticker": "HIMS", "publication_gate": "approved",
        "reviewedHimsEdition": VERSION, "version": VERSION,
        "source_text": source,
    }
    canonical["reports"] = [master if row["ticker"] == "HIMS" else row for row in rows]
    write_json(canonical_path, canonical)
    hims.update(reviewedHimsEdition=VERSION, lastReview=VERSION,
                thesisStatus="REVISADA · CINCO PUERTAS", valuationStatus="MODELO CON RESERVAS")
    catalogue["published_as_of"] = max(catalogue["published_as_of"], VERSION)
    catalogue = selection_catalogue(root, catalogue)
    catalogue["published_as_of"] = max(catalogue["published_as_of"], "2026-12-14")
    write_json(catalogue_file, catalogue)
    current = next(row for row in catalogue["records"] if row["ticker"] == "HIMS")
    public["current_decision"] = {
        "version": "2026-12-14.2", "section": "9.4", "review": delta["gate_receipts"],
        "note": "La valoración del acta original se conserva como antecedente. La decisión vigente es la revisión de 9.4.",
        "valuation": {field:current[field] for field in ("bearTarget","baseTarget","bullTarget",
                     "bearCagr","baseCagr","bullCagr","priceFor15","targetDate","referencePrice","referenceDate")}
    }
    from audit_thesis_standard import load_thesis_framework
    framework=load_thesis_framework()
    from thesis_contract import verify_publication
    from build_thesis_pdfs import reader_print_html
    source=(root/EDITION/"index.html").read_text(encoding="utf-8")
    print_html=reader_print_html(root,source)
    current_coverage={"version":framework["version"],"subsections":printed["subsections"],
                      "parts":framework["parts"],"plan":framework["plan"],
                      "calculations":framework["calculations"]}
    article=(reports/"HIMS/index.html").read_text(encoding="utf-8")
    require('class="previous94"' not in article and 'QA11 anterior ·' not in article,
            "Previous projections belong in the archive")
    for key in ("summary_cases", "projected_income", "projected_cash_balance", "financing_projection",
                "multiple_valuation", "dcf_valuation", "scenario_comparison", "price_cagr", "entry_thresholds",
                "sensitivity_grid", "calculation_reconciliation"):
        require(article.count(f'id="table-{key}"')==1, "Missing current exhibit "+key)
        exhibit=article.split(f'id="table-{key}"',1)[1].split("</table>",1)[0]
        require(all(f'<th scope="row">{case}' in exhibit for case in ("Bear","Base","Bull","Plan")),
                "Missing a current scenario in "+key)
    checked=verify_publication(root,framework,article,print_html,printed)
    for group in ("charts","tables"):
        details={}
        for key,section,title,sub,scope,_ in framework[group]:
            ref=group[:-1]+":"+key
            details[key]={"section":section,"subsection":sub,**checked[ref]}
            if group=="tables":
                details[key]["columns"]=scope
            else:
                details[key]["series"]=framework["series"][key]
        current_coverage[group]=details
    last = article.split('id="sub-6-6"',1)[1].split('</section>',1)[0]
    require(last.count('id="table-direction_verdict"') == 1
            and last.rsplit('id="table-direction_verdict"',1)[1].count('<th scope="row">') == 7
            and last.endswith("</tbody></table></div></div>"), "6.6 must end with the seven verdicts")
    proof = delta["direction_review"]
    require(abs(current["baseTarget"]-proof["parity"]["tracking"])<0.005
            and abs(proof["path"][-2]["multiple"]-delta["multiple"])<1e-6,
            "Delivery cannot diverge from the approved path")
    public["current_decision"]["coverage"]=current_coverage
    write_json(reports / "HIMS-approval.json", public)
    print(f"OK: independently reviewed HIMS, {len(index['files'])} reviewed assets and five gates.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--package", type=Path, required=True)
    args = parser.parse_args()
    package(args.root.resolve(), args.package.resolve())
