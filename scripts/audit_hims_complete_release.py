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

from audit_thesis_standard import Audit, LEXICAL_MASKS, NUMBER_RE, valuation_snapshot
from private_disclosure import configured_terms, contains_private_term

EDITION = "research/hims/framework-2026-12-08.3/edition"
INDEX = EDITION + "/EDITION_FILES.json"
REVIEW = EDITION + "/INDEPENDENT_REVIEW.json"
VERDICTS = EDITION + "/DICTAMENES_HIMS.md"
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
    return doc, {EDITION + "/" + name for name in files if name != DOCUMENTS["pdf"]} | {INDEX, REVIEW, VERDICTS}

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


def private_pdf(root, directory):
    """Check the actual approved download when available. CI prints a transient proof."""
    edition = root / EDITION
    expected = json_file(root / INDEX)["files"][DOCUMENTS["pdf"]]
    record = download_inventory(root)["HIMS"]["pdf"]
    require(all(record.get(k) == expected[k] for k in ("bytes", "sha256")),
            "HIMS Drive receipt does not identify the independently reviewed PDF")
    require(not (edition / DOCUMENTS["pdf"]).exists(), "Do not put the private download in the repository")
    supplied = os.environ.get("MIDAS_HIMS_PRIVATE_PDF")
    if supplied:
        pdf = Path(supplied)
        require(pdf.is_file() and pdf.stat().st_size == expected["bytes"] and digest(pdf) == expected["sha256"],
                "HIMS local PDF differs from the reviewed private edition")
        return pdf
    browser = os.environ.get("MIDAS_PDF_BROWSER") or next(
        (shutil.which(name) for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser")
         if shutil.which(name)), None)
    require(browser, "HIMS print check requires a Chromium browser or a verified local PDF")
    proof = directory / "proof.pdf"
    subprocess.run([browser, "--headless", "--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage",
                    "--disable-background-networking", "--no-pdf-header-footer", "--print-to-pdf-no-header",
                    "--user-data-dir=" + str(directory / "profile"), "--print-to-pdf=" + str(proof),
                    (edition / "index.html").resolve().as_uri()], check=True, timeout=160, capture_output=True)
    require(proof.is_file() and proof.stat().st_size > 8000, "HIMS print proof missing")
    return proof


def delivery(root, dist, catalogue, index):
    downloads = download_inventory(root)
    records = {row["ticker"] for row in catalogue["records"]}
    full = {row["ticker"] for row in json_file(dist / "data/thesis-reports.json")["reports"]}
    require(set(downloads) == records, "Missing or unexpected Drive receipts")
    seen = set()
    for symbol in records:
        expected = {"pdf", "xlsx"} if symbol in full else {"pdf"}
        require(set(downloads[symbol]) == expected, "Incomplete delivery for " + symbol)
        for receipt in downloads[symbol].values():
            require(re.fullmatch(r"[a-zA-Z0-9_-]{20,100}", receipt["id"])
                    and receipt["id"] not in seen and receipt["bytes"] > 1000
                    and re.fullmatch(r"[a-f0-9]{64}", receipt["sha256"]), "Invalid or duplicate Drive receipt")
            seen.add(receipt["id"])
    files = downloads["HIMS"]
    urls = {key: "https://drive.google.com/file/d/" + item["id"] + "/view" for key,item in files.items()}
    article = dist / "reports/HIMS/index.html"
    content = article.read_bytes()
    marker = b'<p class="edition-links">'
    require(content.count(marker) == 1, "HIMS screen-only navigation missing")
    labels = {"pdf":"PDF privado", "xlsx":"Excel de valoración privado"}
    controls = "".join(
        f'<a data-private-file="{key}" href="{urls[key]}" target="_blank" rel="noopener noreferrer">{label} ↗</a> '
        for key,label in labels.items()
    ) + '<a href="../../index.html?view=method#valoracion">Cómo se calcula</a> '
    insertion = controls.encode("utf-8")
    # Screen reader and commentary are versioned separately from the reviewed edition.
    reader = {ext: digest(root / ("src/thesis-reader." + ext)) for ext in ("css", "mjs")}
    enhancement = (f'<link rel="stylesheet" href="../../src/thesis-reader.css?v={reader["css"][:12]}">'
                   f'<script type="module" src="../../src/thesis-reader.mjs?v={reader["mjs"][:12]}"></script>').encode()
    cover = b'<header class="review-cover">'
    require(content.count(cover) == 1, "Missing reviewed cover")
    article.write_bytes(content.replace(marker, marker + insertion, 1).replace(cover, enhancement + cover, 1))
    served = article.read_bytes()
    require(served.count(insertion) == served.count(enhancement) == 1
            and served.replace(insertion, b"", 1).replace(enhancement, b"", 1) == content
            and hashlib.sha256(content).hexdigest() == index["files"]["index.html"]["sha256"],
            "Delivery altered the reviewed article")
    return {"pdf": urls["pdf"], "xlsx": urls["xlsx"], "xlsx_sha256": files["xlsx"]["sha256"],
            "html_sha256": digest(article), "reviewed_html_sha256": digest(root / EDITION / "index.html"),
            "navigation_sha256": hashlib.sha256(insertion).hexdigest(),
            "reader_sha256": reader,
            "delivery_change": "Screen navigation, two-column layout and a PESTEL reading guide. The underlying reviewed document and private PDF remain intact."}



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
    audit = Audit(root)
    audit.framework_content("HIMS", {
        "source_text": framework_source, "section_layout": review.get("section_layout"),
        "framework_version": index["header"]["framework_version"],
    })
    audit.quality("HIMS", source, review, registry_hash, numeric_coverage_digest(expected))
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
    for name in (REVIEW, VERDICTS):
        text = (root / name).read_text(encoding="utf-8")
        require(not PRIVATE.search(text) and not contains_private_term(text, terms),
                "Private content in HIMS independent review")
    return index, review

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
    public = dict(review, released_artifact={
        "publication_status": "five_independent_gates",
        "html": URL + "/index.html",
        **delivery(root, dist, catalogue, index),
        "registry": URL + "/" + DOCUMENTS["numeric_registry"],
        "asset_index": URL + "/EDITION_FILES.json",
        "evidence_index": URL + "/" + DOCUMENTS["evidence_index"],
        "pdf_sha256": index["files"][DOCUMENTS["pdf"]]["sha256"],
    })
    write_json(reports / "HIMS-approval.json", public)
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
    write_json(catalogue_file, catalogue)
    print(f"OK: independently reviewed HIMS, {len(index['files'])} reviewed assets and five gates.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--package", type=Path, required=True)
    args = parser.parse_args()
    package(args.root.resolve(), args.package.resolve())
