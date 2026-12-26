#!/usr/bin/env python3
"""Structural and evidence-contract checks for MIDAS thesis publication.

This verifies declared bindings, coverage and reviewer separation. It does not
certify economic assumptions, source truth, review quality or investment merit.
Run: python3 scripts/audit_thesis_standard.py --root .
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
from typing import Any

STANDARD_VERSION = "2026-12-08"
VALUATION_FIELDS = (
    "referencePrice", "referenceDate", "targetDate", "bearTarget", "baseTarget",
    "bullTarget", "bearCagr", "baseCagr", "bullCagr", "priceFor15", "currency",
)
KINDS = {
    "reported_fact", "archived_market_observation", "analyst_assumption",
    "management_guidance_point", "calculated", "method_constant", "structural_metadata",
}
APPROVED = {"approved", "approved_with_exceptions"}
HASH_RE = re.compile(r"^[0-9a-f]{64}$")
NUMBER_RE = re.compile(r"(?<![\d.,])[-+−]?\d+(?:[.,]\d+)*(?:[ \t]*%)?")
LEXICAL_MASKS = (
    re.compile(r"https?://[^\s)>]+"),
    re.compile(r"\[(?:[A-Z][A-Z0-9_.-]*)(?:[;, ]+[A-Z][A-Z0-9_.-]*)*\]"),
    re.compile(r"\bGLP[-‑–]?\d+\b", re.I),
    re.compile(r"\bQA\d+(?:\.\d+)*\b", re.I),
    re.compile(r"\b(?:10[-‑–]?[KQ]|8[-‑–]?K)\b", re.I),
    re.compile(r"\b(?:research|data)/[^\s`)>]+"),
)


def load_thesis_framework() -> dict[str, Any]:
    """Read the exact catalogue used by the portal, without executing JS."""
    path = Path(__file__).resolve().parents[1] / "src/thesis-report.mjs"
    match = re.search(r"export const THESIS_FRAMEWORK = Object\.freeze\((\{[\s\S]*?\})\);", path.read_text(encoding="utf-8"))
    if not match:
        raise ValueError("Missing canonical thesis framework")
    framework = json.loads(match.group(1))
    sections, charts = framework["sections"], framework["charts"]
    section_ids = [item[0] for item in sections]
    chart_ids = [item[0] for item in charts]
    if not framework["version"] or len(set(section_ids)) != len(section_ids) or len(set(chart_ids)) != len(chart_ids) or not charts or any(item[1] not in section_ids for item in charts):
        raise ValueError("Invalid canonical thesis framework")
    sub = framework.get("subsections")
    if not isinstance(sub, dict) or set(sub) != set(section_ids) or any(not isinstance(items, list) or not items or len(set(items)) != len(items) or any(not isinstance(s, str) or not s.strip() for s in items) for items in sub.values()):
        raise ValueError("Invalid canonical thesis subheadings")
    for kind in ("charts", "tables"):
        rows = framework.get(kind)
        if not isinstance(rows, list) or not rows or any(not isinstance(row, list) or len(row) != 6 for row in rows):
            raise ValueError("Invalid canonical " + kind + " catalogue")
        if len({row[0] for row in rows}) != len(rows):
            raise ValueError("Duplicate canonical " + kind + " ID")
        for cid, section, title, subsection, spec, scope in rows:
            if not all(isinstance(value, str) and value.strip() for value in (cid, section, title, subsection, scope)) or section not in sub or subsection not in sub[section]:
                raise ValueError("Invalid canonical " + kind + " location")
            if kind == "tables":
                if not isinstance(spec, list) or not spec or any(not isinstance(column, str) or not column.strip() for column in spec) or len(set(spec)) != len(spec):
                    raise ValueError("Invalid canonical table columns")
            elif not isinstance(spec, str) or not spec.strip():
                raise ValueError("Invalid canonical chart format")
    from thesis_contract import validate_frame
    validate_frame(framework)
    return framework



# Web-only installments authorized by the owner; never count these as certified.
PROGRESS_FORMAT = "epigraph_progress_v1"
PROGRESS_SOURCE_HOSTS = set(["www.sec.gov","rocketlabcorp.com","investors.rocketlabcorp.com","sia.org","www.brycetech.com","nova.space","www.weforum.org","www.sda.mil","www.ssc.spaceforce.mil","new.spacex.com","fireflyspace.com","mda.space","ir.spacex.com","ir.rdw.com","investor.iridium.com","docs.fcc.gov","www.kratosdefense.com","www.roic.ai"])
RKLB_MARKET_URLS = frozenset(["https://www.nasa.gov/news-release/nasa-selects-first-vendors-for-space-weather-constellation/", "https://finance.yahoo.com/quote/RKLB/history/", "https://finance.yahoo.com/quote/SPY/history/", "https://finance.yahoo.com/quote/UFO/history/", "https://www.procureetfs.com/ufo/", "https://home.treasury.gov/resource-center/data-chart-center/interest-rates", "https://pages.stern.nyu.edu/adamodar/New_Home_Page/home.htm", "https://stockanalysis.com/stocks/rklb/history/"])
PROGRESS_UNSAFE = re.compile(r"https?://|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|file://|/Users/|/mnt/data/|\bpersonal_[a-z0-9_]+|github_pat_|ghp_|refresh_token|private_key|[<>]", re.I)

def validate_epigraph_progress(item, row):
    """Match the browser's distinct provisional schema. No private links or final values."""
    from datetime import date
    from urllib.parse import urlsplit
    def exact(obj, keys):
        return isinstance(obj, dict) and set(obj) == set(keys)
    def clean(value, maximum, minimum=1):
        return isinstance(value, str) and minimum <= len(value.strip()) and len(value) <= maximum and not PROGRESS_UNSAFE.search(value)
    def require(ok):
        if not ok:
            raise ValueError("Unsafe web-only epigraph report")
    require(exact(item, ("ticker","format","publication_gate","gate_status","document_date","epigraphs","evidence_sources")))
    require(isinstance(row, dict) and row.get("ticker") == item["ticker"] and item["format"] == PROGRESS_FORMAT and item["publication_gate"] == "pending")
    require(isinstance(item["gate_status"], str) and bool(re.fullmatch(r"[0-4]/5", item["gate_status"])))
    require(isinstance(item["document_date"], str) and bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", item["document_date"])))
    require(date.fromisoformat(item["document_date"]).isoformat() == item["document_date"])
    fields = ("bearTarget","baseTarget","bullTarget","bearCagr","baseCagr","bullCagr","priceFor15","extraordinaryTarget","extraordinaryCagr")
    require("PROVISIONAL" in row.get("thesisStatus", "") and row.get("valuationStatus") == "PENDIENTE" and all(row.get(k) is None for k in fields))
    require(isinstance(item["evidence_sources"], list) and 1 <= len(item["evidence_sources"]) <= 150)
    ids = set()
    for source in item["evidence_sources"]:
        require(exact(source, ("id","title","url","locator")))
        sid = source["id"]
        require(isinstance(sid, str) and bool(re.fullmatch(r"[A-Z][A-Z0-9-]{0,23}", sid)) and sid not in ids)
        require(clean(source["title"], 200) and clean(source["locator"], 900))
        require(isinstance(source["url"], str) and bool(re.fullmatch(r"https://[a-z0-9.-]+/[A-Za-z0-9._~/-]+", source["url"])))
        url = urlsplit(source["url"])
        require((url.hostname in PROGRESS_SOURCE_HOSTS or (item["ticker"] == "RKLB" and source["url"] in RKLB_MARKET_URLS)) and not (url.username or url.password or url.port or url.query or url.fragment))
        ids.add(sid)
    framework = load_thesis_framework()
    numbers = {f"{i}.{j}" for i, (section, _) in enumerate(framework["sections"], 1) for j in range(1, len(framework["subsections"][section])+1)}
    numbers.update(framework["parts"])
    require(isinstance(item["epigraphs"], list) and 1 <= len(item["epigraphs"]) <= len(numbers) and len(json.dumps(item,ensure_ascii=False,separators=(",",":"))) <= 600000)
    seen = set()
    for e in item["epigraphs"]:
        require(exact(e, ("id","status","body","refs","tables")))
        require(isinstance(e["id"], str) and e["id"] in numbers and e["id"] not in seen and e["status"] in ("developed","in_progress") and clean(e["body"],12000,60))
        require(isinstance(e["refs"], list) and bool(e["refs"]) and all(isinstance(s,str) and s in ids for s in e["refs"]) and len(set(e["refs"])) == len(e["refs"]))
        require(isinstance(e["tables"],list) and len(e["tables"]) <= 6)
        seen.add(e["id"])
        for t in e["tables"]:
            require(exact(t, ("title","columns","rows")) and clean(t["title"],200))
            require(isinstance(t["columns"],list) and 2 <= len(t["columns"]) <= 12 and all(clean(v,180) for v in t["columns"]))
            require(isinstance(t["rows"],list) and 1 <= len(t["rows"]) <= 80 and all(isinstance(values,list) and len(values)==len(t["columns"]) and all(clean(v,1000) for v in values) for values in t["rows"]))
    return item


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def source_sha256(source_text: str) -> str:
    return sha256_bytes(source_text.encode("utf-8"))


def valuation_snapshot(record: dict[str, Any]) -> dict[str, Any]:
    """The fixed financial fields protected for legacy reports."""
    return {key: record.get(key) for key in VALUATION_FIELDS}


def extract_numeric_tokens(text: str) -> list[str]:
    """Return visible numeric tokens, with order and multiplicity preserved.

    Omit URL paths, bracketed source IDs and lexical product/form/version names
    (GLP-1, 10-Q, QA11). Dates, fiscal years, quantities and formula constants
    remain candidates. Use this same function to generate coverage records.
    """
    masked = text
    for pattern in LEXICAL_MASKS:
        masked = pattern.sub(lambda match: " " * len(match.group()), masked)
    return [match.group().strip() for match in NUMBER_RE.finditer(masked)]


def structural_line_allowed(line: str) -> bool:
    """Narrow allowlist for a whole-line metadata exemption.

    Other metadata mixed with prose can use economic blocks whose numeric
    occurrences point to explicit structural_metadata records instead.
    """
    value = line.strip()
    if not extract_numeric_tokens(value):
        return True
    if re.fullmatch(r"(?:#{1,6}\s*)?\d{1,2}[.)]\s+[^\d]+", value):
        return True
    if re.fullmatch(r"(?:Página|Pág\.?|Page)\s+\d+(?:\s+(?:de|of)\s+\d+)?", value, re.I):
        return True
    date = r"(?:\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{4})"
    if re.fullmatch(rf"(?:Fecha(?: de (?:corte|publicación|realización))?|Corte documental|As of)\s*[:·]?\s*{date}\.?", value, re.I):
        return True
    if re.fullmatch(date, value):
        return True
    return False


def _finite(value: Any) -> bool:
    if isinstance(value, float):
        return math.isfinite(value)
    if isinstance(value, dict):
        return all(_finite(v) for v in value.values())
    if isinstance(value, list):
        return all(_finite(v) for v in value)
    return True


def _nonempty(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_direction_review(record):
    """Fail closed for new releases. Reviewer evidence is required alongside mechanical checks."""
    def need(condition, reason):
        if not condition:
            raise ValueError(reason)
    def finite(x):
        return type(x) in (float, int) and math.isfinite(x)
    need(isinstance(record, dict), "G01: missing direction_review")
    def documented(part, fields):
        return isinstance(part, dict) and all(_nonempty(part.get(k)) for k in fields)
    need(documented(record.get("sources"), ("initial", "latest", "outturn", "strategy", "scope")),
         "G01: incomplete forecast evidence")
    decisions = record.get("verdict")
    fields = {"annual", "long_term", "bias", "current", "both_sides", "reservations", "decision"}
    need(isinstance(decisions, dict) and set(decisions) == fields
         and all(documented(v, ("finding", "evidence", "effect")) for v in decisions.values())
         and decisions["bias"]["finding"] in ("conservador", "neutral", "optimista", "no identificable")
         and record.get("last_in_66") is True, "G02: unsupported or misplaced 6.6 verdict")
    need(documented(record, ("counterfactual", "constants", "order", "bridge"))
         and record.get("reputation_premium") == 0, "G03: missing control or duplicate premium")
    path = record.get("path")
    need(isinstance(path, list) and len(path) >= 2 and path[0].get("kind") == "control"
         and sum(p.get("kind") == "base" for p in path) == 1, "G03: missing 9.1 stages")
    for step in path:
        need(documented(step, ("driver", "reason")) and all(finite(step.get(k)) for k in
             ("sales", "gross", "ebit", "flow", "raised", "shares", "total", "multiple"))
             and type(step.get("feasible")) is bool, "G03: incomplete causal path")
        if step["feasible"]:
            ref, years = record.get("reference"), record.get("years")
            need(all(finite(x) and x > 0 for x in (ref, years, step.get("price"), step["total"], step["multiple"]))
                 and finite(step.get("cagr")) and finite(step.get("entry"))
                 and abs((step["price"]/ref)**(1/years)-1-step["cagr"]) < 1e-8
                 and abs(step["price"]/1.15**years-step["entry"]) < 1e-6,
                 "G03: inconsistent output or horizon")
        else:
            need(all(step.get(k) is None for k in ("price", "entry", "cagr", "five")),
                 "G04: return without continuity")
    price = next(p["price"] for p in path if p["kind"] == "base")
    probes = record.get("probes", {})
    need(isinstance(probes, dict) and all(probes.get(k) is True for k in
         ("empty_method", "missing", "nonpositive", "history", "funding", "eligibility", "dilution", "restore")),
         "G04: missing native stress evidence")
    for driver in ("sales", "margin", "cost", "rate"):
        pair = probes.get(driver)
        need(isinstance(pair, list) and len(pair) == 2 and all(finite(x) for x in pair)
             and finite(price) and min(pair) < price < max(pair), "G04: no two-sided test of " + driver)
    meta = record.get("native", {})
    need(isinstance(meta, dict) and meta.get("mime") == "application/vnd.google-apps.spreadsheet"
         and meta.get("locale") == "es_ES" and meta.get("recalc") == "ON_CHANGE"
         and meta.get("errors") == meta.get("missing") == 0 and meta.get("cells", 0) > 0
         and meta.get("conditional", 0) > 0 and meta.get("protectedRanges", 0) > 0
         and len(meta.get("series", [])) >= 7 and all(a and all(n > 0 for n in a) for a in meta["series"])
         and all(meta.get(k) is True for k in ("ownerOnly", "native", "denied", "master_copy"))
         and all(re.fullmatch(r"[a-f0-9]{64}", meta.get(k, "")) for k in ("receipt", "destination")),
         "G05: failed native sheet or private delivery")
    need(all(finite(record.get("parity", {}).get(k)) and abs(record["parity"][k]-price) < (1e-6 if k in ("model","sheets") else 0.005)
             for k in ("model", "sheets", "web", "pdf", "tracking")), "G05: cross-channel divergence")


class Audit:
    framework = staticmethod(load_thesis_framework)

    def __init__(self, root: Path):
        self.root = root.resolve()
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.legacy: list[str] = []
        self.current: list[str] = []
        self.owner_authorized: list[str] = []

    def fail(self, ticker: str, message: str) -> None:
        self.errors.append(f"{ticker}: {message}")

    def path(self, relative: Any, ticker: str) -> Path | None:
        if not _nonempty(relative):
            self.fail(ticker, "missing repository-relative evidence path")
            return None
        path = (self.root / relative).resolve()
        if Path(relative).is_absolute() or not path.is_relative_to(self.root):
            self.fail(ticker, f"evidence path escapes repository: {relative}")
            return None
        if not path.is_file():
            self.fail(ticker, f"evidence file missing: {relative}")
            return None
        return path

    def read(self, relative: str, ticker: str) -> tuple[Any, str] | tuple[None, None]:
        path = self.path(relative, ticker)
        if path is None:
            return None, None
        raw = path.read_bytes()
        try:
            result = json.loads(raw)
        except (ValueError, UnicodeDecodeError) as exc:
            self.fail(ticker, f"invalid JSON {relative}: {exc}")
            return None, None
        if not _finite(result):
            self.fail(ticker, f"non-finite number in {relative}")
        return result, sha256_bytes(raw)

    def registry(self, ticker: str, registry: Any) -> dict[str, dict[str, Any]]:
        if not isinstance(registry, dict):
            self.fail(ticker, "numeric registry must be an object")
            return {}
        if not registry.get("schema_version") or not registry.get("units"):
            self.fail(ticker, "registry requires schema_version and units")
        sources = registry.get("sources")
        if not isinstance(sources, list):
            self.fail(ticker, "registry sources must be a list")
            sources = []
        source_map = {}
        for src in sources:
            if not isinstance(src, dict) or not _nonempty(src.get("id")):
                self.fail(ticker, "source requires a stable id")
                continue
            sid = src["id"]
            if sid in source_map:
                self.fail(ticker, f"duplicate source id {sid}")
            source_map[sid] = src
            if not isinstance(src.get("url"), str) or not re.match(r"^https://[^\s]+$", src["url"]):
                self.fail(ticker, f"source {sid} lacks a public HTTPS URL")
            if not _nonempty(src.get("locator")):
                self.fail(ticker, f"source {sid} lacks a precise locator")
        rows = registry.get("records")
        if not isinstance(rows, list) or not rows:
            self.fail(ticker, "numeric registry records must be a nonempty list")
            return {}
        record_map = {}
        for row in rows:
            if not isinstance(row, dict) or not _nonempty(row.get("id")):
                self.fail(ticker, "numeric record requires a stable id")
                continue
            rid = row["id"]
            if rid in record_map:
                self.fail(ticker, f"duplicate numeric id {rid}")
            record_map[rid] = row
            kind = row.get("kind")
            if kind not in KINDS:
                self.fail(ticker, f"{rid}: unknown numeric kind {kind!r}")
            if "value" not in row or not _finite(row.get("value")):
                self.fail(ticker, f"{rid}: missing or non-finite value")
            if kind != "structural_metadata" and type(row.get("value")) not in (int, float):
                self.fail(ticker, f"{rid}: expected a finite numeric value, not text, Boolean or container")
            for name in ("unit", "status"):
                if not _nonempty(row.get(name)):
                    self.fail(ticker, f"{rid}: missing {name}")
            pointer = row.get("json_pointer")
            if pointer is not None and (not isinstance(pointer, str) or not pointer.startswith("/")):
                self.fail(ticker, f"{rid}: invalid json_pointer")
            refs = row.get("source_refs", [])
            if not isinstance(refs, list) or any(not isinstance(ref, str) for ref in refs):
                self.fail(ticker, f"{rid}: source_refs must contain source IDs")
                refs = []
            for ref in refs:
                if ref not in source_map:
                    self.fail(ticker, f"{rid}: unresolved source {ref}")
            if kind in {"reported_fact", "archived_market_observation", "management_guidance_point"} and not refs:
                self.fail(ticker, f"{rid}: fact, market observation or management guidance lacks source")
            if kind in {"analyst_assumption", "method_constant", "structural_metadata"} and not _nonempty(row.get("reason")):
                self.fail(ticker, f"{rid}: {kind} lacks reason")
            if kind == "analyst_assumption" and not row.get("limitations"):
                self.fail(ticker, f"{rid}: assumption lacks limitations/range discussion")
            if kind == "calculated":
                if not _nonempty(row.get("formula")):
                    self.fail(ticker, f"{rid}: calculated value lacks formula")
                if not isinstance(row.get("operands"), list) or not row["operands"]:
                    self.fail(ticker, f"{rid}: calculated formula lacks operand IDs")
        for rid, row in record_map.items():
            for operand in row.get("operands", []) if isinstance(row.get("operands", []), list) else []:
                if not isinstance(operand, str) or operand not in record_map:
                    self.fail(ticker, f"{rid}: unresolved operand {operand!r}")
        visiting, visited = set(), set()

        def visit(rid: str) -> None:
            if rid in visiting:
                self.fail(ticker, f"cyclic numeric dependency at {rid}")
                return
            if rid in visited:
                return
            visiting.add(rid)
            operands = record_map[rid].get("operands", [])
            for dep in operands if isinstance(operands, list) else []:
                if isinstance(dep, str) and dep in record_map:
                    visit(dep)
            visiting.remove(rid)
            visited.add(rid)

        for rid in record_map:
            visit(rid)
        gaps = registry.get("gaps")
        if not isinstance(gaps, list):
            self.fail(ticker, "registry requires an explicit gaps list")
        else:
            for gap in gaps:
                if not isinstance(gap, dict) or gap.get("blocking", gap.get("material", True)):
                    self.fail(ticker, f"unresolved blocking numeric gap: {gap}")
                else:
                    self.warnings.append(f"{ticker}: declared nonblocking numeric limitation: {gap}")
        return record_map

    def coverage(self, ticker: str, source: str, coverage: Any, records: dict[str, Any]) -> None:
        if not isinstance(coverage, dict):
            self.fail(ticker, "numeric coverage must be an object")
            return
        if coverage.get("source_sha256") != source_sha256(source):
            self.fail(ticker, "numeric coverage is not bound to current source_text")
        lines = source.splitlines()
        blocks = coverage.get("blocks")
        if not isinstance(blocks, list):
            self.fail(ticker, "numeric coverage blocks must be a list")
            return
        covered = Counter()
        for i, block in enumerate(blocks):
            if not isinstance(block, dict):
                self.fail(ticker, f"coverage block {i} must be an object")
                continue
            start, end = block.get("start_line"), block.get("end_line")
            if type(start) is not int or type(end) is not int or not (1 <= start <= end <= len(lines)):
                self.fail(ticker, f"coverage block {i} has invalid 1-based line range")
                continue
            text = "\n".join(lines[start - 1:end])
            tokens = extract_numeric_tokens(text)
            for line_no in range(start, end + 1):
                if extract_numeric_tokens(lines[line_no - 1]):
                    covered[line_no] += 1
            if not _nonempty(block.get("reason")):
                self.fail(ticker, f"coverage block {i} lacks reason")
            if block.get("kind") == "structural_metadata":
                if any(not structural_line_allowed(line) for line in lines[start - 1:end]):
                    self.fail(ticker, f"coverage block {i} improperly exempts economic prose as metadata")
                continue
            if block.get("kind") != "economic":
                self.fail(ticker, f"coverage block {i} has unknown kind")
            refs = block.get("record_ids")
            if not isinstance(refs, list) or not refs:
                self.fail(ticker, f"coverage block {i} lacks record_ids")
                refs = []
            for ref in refs:
                if ref not in records:
                    self.fail(ticker, f"coverage block {i} unresolved numeric record {ref}")
            numbers = block.get("numbers")
            if not isinstance(numbers, list):
                self.fail(ticker, f"coverage block {i} requires occurrence-level numbers")
                continue
            actual = []
            for number in numbers:
                if not isinstance(number, dict) or not _nonempty(number.get("raw")):
                    self.fail(ticker, f"coverage block {i} invalid number occurrence")
                    continue
                actual.append(number["raw"])
                targets = number.get("record_ids")
                if not isinstance(targets, list) or not targets:
                    self.fail(ticker, f"coverage block {i} orphan numeric occurrence {number['raw']}")
                    continue
                for target in targets:
                    if target not in records or target not in refs:
                        self.fail(ticker, f"coverage block {i} unresolved occurrence binding {target}")
            if Counter(actual) != Counter(tokens):
                self.fail(ticker, f"coverage block {i} numeric tokens/multiplicities do not match source")
        for line_no, line in enumerate(lines, start=1):
            if extract_numeric_tokens(line) and covered[line_no] != 1:
                self.fail(ticker, f"line {line_no}: numeric coverage count {covered[line_no]}, expected 1")

    def framework_content(self, ticker: str, report: dict[str, Any]) -> None:
        """Check exact current chapter anchors and subsection titles in the report itself."""
        framework = self.framework()
        if report.get("framework_version") != framework["version"]:
            self.fail(ticker, "G05: report does not declare the current framework_version")
            return
        expected = [item[0] for item in framework["sections"]]
        layout = report.get("section_layout")
        if not isinstance(layout, list) or any(not isinstance(item, list) or len(item) != 2 or not isinstance(item[1], str) or not item[1].strip() for item in layout) or [item[0] for item in layout] != expected[1:]:
            self.fail(ticker, "G05: current source chapter anchors absent or out of order")
            return
        lines = report["source_text"].splitlines()
        bounds = [0]
        for _, anchor in layout:
            hits = [i for i, line in enumerate(lines) if line.strip() == anchor]
            if len(hits) != 1 or hits[0] <= bounds[-1]:
                self.fail(ticker, "G05: invalid or ambiguous current chapter anchor: " + anchor)
                return
            bounds.append(hits[0])
        bounds.append(len(lines))
        for i, sid in enumerate(expected):
            headings = [line.strip()[4:].strip() for line in lines[bounds[i]:bounds[i+1]] if line.strip().startswith("### ")]
            if headings != framework["subsections"][sid]:
                self.fail(ticker, f"G05: current source subheadings absent or out of order in {sid}")

    def framework_coverage(self, ticker: str, coverage: Any) -> None:
        """Reject undeclared slots before checking both rendered manifests."""
        framework = self.framework()
        if not isinstance(coverage, dict) or coverage.get("version") != framework["version"]:
            self.fail(ticker, "G05: missing or mismatched framework_coverage version")
            return
        if any(row[0] == "operating_kpis" for row in framework["tables"]):
            current = coverage.get("operating_review",{})
            evidence_keys = ("forecast_errors","perimeter","commercial_unit","margin_causes",
                             "funding_timeline","strategic_case","transition","adversarial","delivery")
            if not isinstance(current,dict) or not all(_nonempty(current.get(k)) for k in evidence_keys):
                self.fail(ticker,"G02–G05: incomplete operational evidence")
            else:
                checks=current.get("perturbations",{})
                for key in ("guidance","customers","costs","prior_target"):
                    pair=checks.get(key) if isinstance(checks,dict) else None
                    if (not isinstance(pair,list) or len(pair)!=2
                            or any(type(v) not in (int,float) or not math.isfinite(v) for v in pair)
                            or (pair[0]==pair[1]) != (key=="prior_target")):
                        self.fail(ticker,"G05: economic dependency not demonstrated for "+key)
        if any(row[0] == "direction_verdict" for row in framework["tables"]):
            try:
                validate_direction_review(coverage.get("direction_review"))
            except (ValueError, KeyError, TypeError, AttributeError, ArithmeticError) as error:
                self.fail(ticker, str(error) or "Invalid direction_review")
        if any(row[0] == "goal_landing" for row in framework["tables"]):
            review = coverage.get("plan_review")
            if not isinstance(review, dict) or not all(_nonempty(review.get(k)) for k in
                    ("history","scope","cause","countercase","delivery")):
                self.fail(ticker,"G01–G05: missing evidence about strategic and financial targets")
            elif review.get("eligible") is False:
                if not all(_nonempty(review.get(k)) for k in ("reason","alternative","reopen")):
                    self.fail(ticker,"G02: unsupported departure from management plan")
            elif review.get("eligible") is not True or not isinstance(review.get("goals"),list) or not review["goals"]:
                self.fail(ticker,"G02: eligible plan must anchor the central path")
            else:
                ids = set()
                def number(x):
                    return type(x) in (int,float) and math.isfinite(x)
                for goal in review["goals"]:
                    if (not isinstance(goal,dict) or not all(isinstance(goal.get(k),str) and goal[k].strip()
                            for k in ("id","source","period","unit")) or goal["id"] in ids
                            or not all(number(goal.get(k)) for k in ("target","base"))
                            or not isinstance(goal.get("movements"),list) or not goal["movements"]):
                        self.fail(ticker,"G01–G03: incomplete or repeated management target")
                        continue
                    ids.add(goal["id"])
                    seen=set()
                    total=goal["target"]
                    for change in goal["movements"]:
                        if (not isinstance(change,dict) or not all(isinstance(change.get(k),str) and change[k].strip()
                                for k in ("id","support","challenge","review","formula"))
                                or change["id"] in seen or not number(change.get("amount"))):
                            self.fail(ticker,"G02–G04: unexplained or duplicate plan movement")
                            continue
                        total+=change["amount"]
                        seen.add(change["id"])
                    if not math.isclose(goal["base"],total,rel_tol=1e-10,abs_tol=1e-7):
                        self.fail(ticker,"G03: unexplained difference against management plan")
                    for side in ("up","down"):
                        proof=goal.get(side)
                        if (not isinstance(proof,list) or len(proof)!=2 or not all(number(x) for x in proof)
                                or proof[0]==proof[1]):
                            self.fail(ticker,"G04/G05: missing bidirectional target test")
        if any(row[0] == "cash_exit_sensitivity" for row in framework["tables"]):
            checks = coverage.get("cash_review")
            if not isinstance(checks, dict) or not all(_nonempty(checks.get(k)) for k in ('timing', 'reconciliation', 'sample', 'divergence', 'terminal_choice', 'countercase', 'double_count', 'delivery', 'selection_inputs', 'persistence_evidence', 'economic_bridge', 'independence_test')):
                self.fail(ticker, "G03/G04/G05: missing cash decision evidence for 9.4")
            elif checks.get("sensitivity_refs") != ['selected', 'current', 'median', 'mean', 'peers', 'down20', 'up20']:
                self.fail(ticker, "G05: incomplete sensitivity references for 9.4")
        if coverage.get("sections") != [section[0] for section in framework["sections"]]:
            self.fail(ticker, "G05: required thesis chapters absent or out of order")
        if coverage.get("subsections") != framework["subsections"]:
            self.fail(ticker, "G05: required thesis subheadings absent or out of order")
        def evidence(value: Any) -> bool:
            return isinstance(value, list) and bool(value) and all(_nonempty(item) for item in value)
        for kind, singular in (("tables", "table"), ("charts", "chart")):
            expected = {row[0]: row for row in framework[kind]}
            supplied = coverage.get(kind)
            if not isinstance(supplied, list) or any(not isinstance(row, dict) or not _nonempty(row.get("id")) for row in supplied):
                self.fail(ticker, f"G05: required {singular} catalogue missing or invalid")
                continue
            ids = [row["id"] for row in supplied]
            if len(set(ids)) != len(ids) or ids != list(expected):
                self.fail(ticker, f"G05: required {singular} catalogue missing, duplicated or out of order")
                continue
            for item in supplied:
                cid = item["id"]
                required = expected.get(cid)
                section, subsection = item.get("section"), item.get("subsection")
                if not isinstance(section, str) or section not in framework["subsections"] or subsection not in framework["subsections"][section] or (required is not None and (section, subsection) != (required[1], required[3])):
                    self.fail(ticker, f"G05: {singular} {cid} has incorrect chapter or subsection")
                if item.get("status") == "not_applicable":
                    if (len(str(item.get("reason","")).strip())<12 or not evidence(item.get("source_refs"))
                            or not all(_nonempty(item.get(k)) for k in ("web_locator","pdf_locator"))):
                        self.fail(ticker,f"G05: {singular} {cid} requires a visible reason and evidence")
                elif item.get("status") == "rendered":
                    if not all(_nonempty(item.get(key)) for key in ("web_locator", "pdf_locator")) or not evidence(item.get("source_refs")):
                        self.fail(ticker, f"G05: {singular} {cid} requires web/PDF locators and data references")
                    if kind=="charts" and framework.get("series") and item.get("series")!=framework["series"][cid]:
                        self.fail(ticker,f"G05: incorrect series for {cid}")
                    if kind == "tables":
                        columns = item.get("columns")
                        if not evidence(columns) or len(set(columns)) != len(columns) or (required is not None and (
                                any(col not in columns for col in required[4])
                                if framework["version"] == "2026-12-11.1" else columns != required[4])):
                            self.fail(ticker, f"G05: table {cid} lacks required columns")
                elif item.get("status") == "owner_exception" and required is not None:
                    approval = item.get("owner_approval")
                    if not _nonempty(item.get("reason")) or not _nonempty(approval) or not evidence(item.get("source_refs")):
                        self.fail(ticker, f"G05: {singular} {cid} exception requires express owner authorization and evidence")
                    elif not re.fullmatch(r"https://[^\s]+", approval):
                        self.path(approval.split("#", 1)[0], ticker)
                else:
                    self.fail(ticker, f"G05: required {singular} {cid} unresolved; no certification")

    def quality(self, ticker: str, source: str, quality: Any, registry_hash: str, coverage_hash: str, records) -> None:
        if not isinstance(quality, dict):
            self.fail(ticker, "quality review must be an object")
            return
        for key, expected in (
            ("ticker", ticker), ("standard_version", STANDARD_VERSION),
            ("source_sha256", source_sha256(source)),
            ("numeric_registry_sha256", registry_hash),
            ("numeric_coverage_sha256", coverage_hash),
        ):
            if quality.get(key) != expected:
                self.fail(ticker, f"quality review {key} mismatch")
        self.framework_coverage(ticker, quality.get("framework_coverage"))
        # Only the separately hash-checked 2026-12-11.1 signed HIMS master
        # predates this contract. Its current delivery is checked at packaging.
        if self.framework()["version"] != "2026-12-11.1":
            from thesis_contract import verify_candidate
            try:
                verify_candidate(self.framework(),quality.get("framework_coverage"),records,ticker)
            except (ValueError,TypeError,KeyError,AttributeError) as exc:
                self.fail(ticker,"G05: "+str(exc))
        author = quality.get("report_author")
        if not _nonempty(author):
            self.fail(ticker, "quality review requires report_author")
        manifest = quality.get("model_manifest")
        if not isinstance(manifest, dict) or not HASH_RE.fullmatch(str(manifest.get("sha256", ""))):
            self.fail(ticker, "quality review requires model_manifest path and SHA-256")
        else:
            path = self.path(manifest.get("path"), ticker)
            if path and sha256_bytes(path.read_bytes()) != manifest["sha256"]:
                self.fail(ticker, "quality review model_manifest SHA-256 mismatch")
        if quality.get("material_gaps") != []:
            self.fail(ticker, "quality review must explicitly declare no unresolved material_gaps")
        gates = quality.get("gates")
        if not isinstance(gates, list) or [g.get("id") for g in gates if isinstance(g, dict)] != [f"G0{i}" for i in range(1, 6)]:
            self.fail(ticker, "quality review requires five sequential G01..G05 gate records")
            return
        # Only the separately hash-checked 2026-12-11.1 signed HIMS master
        # predates this contract. Its current delivery is checked at packaging.
        if self.framework()["version"] != "2026-12-11.1":
            from thesis_contract import extraction_binding
            g05 = gates[-1]
            try:
                binding=g05["extraction"]
                artifact=self.path(binding["path"],ticker)
                if (not artifact or binding["path"] not in g05["evidence"]
                        or sha256_bytes(artifact.read_bytes())!=binding["sha256"]
                        or json.loads(artifact.read_text(encoding="utf-8"))!=extraction_binding(
                            ticker,self.framework(),quality["framework_coverage"],g05)):
                    self.fail(ticker,"G05: independent extraction does not match the reviewed artifacts")
            except (ValueError,TypeError,KeyError,AttributeError):
                self.fail(ticker,"G05: missing independent extraction for this document version")
        for gate in gates:
            gid = gate["id"]
            if gate.get("status") not in APPROVED:
                self.fail(ticker, f"{gid}: no independent approved verdict")
            reviewer, gate_author = gate.get("reviewer"), gate.get("author")
            if not _nonempty(reviewer) or not _nonempty(gate_author):
                self.fail(ticker, f"{gid}: reviewer and author must be named")
            elif reviewer.strip().casefold() in {gate_author.strip().casefold(), str(author).strip().casefold()}:
                self.fail(ticker, f"{gid}: self approval is not independent review")
            for field in ("scope", "reviewed_at"):
                if not _nonempty(gate.get(field)):
                    self.fail(ticker, f"{gid}: missing {field}")
            if not isinstance(gate.get("evidence"), list) or not gate["evidence"] or any(not _nonempty(e) for e in gate["evidence"]):
                self.fail(ticker, f"{gid}: review evidence is required")
            else:
                for evidence in gate["evidence"]:
                    if re.match(r"^https://[^\s]+$", evidence):
                        continue
                    self.path(evidence.split("#", 1)[0], ticker)

    def run(self) -> dict[str, Any]:
        reports_data, _ = self.read("data/thesis-reports.json", "repository")
        records_data, _ = self.read("data/public-theses.json", "repository")
        legacy_data, _ = self.read("data/thesis-standard-legacy.json", "repository")
        if not all(isinstance(d, dict) for d in (reports_data, records_data, legacy_data)):
            return self.result()
        records = {r["ticker"]: r for r in records_data.get("records", []) if isinstance(r, dict) and "ticker" in r}
        legacy = legacy_data.get("reports", {})
        if not isinstance(legacy, dict):
            self.fail("repository", "legacy reports must be a mapping")
            legacy = {}
        for report in reports_data.get("reports", []):
            ticker = report.get("ticker", "UNKNOWN")
            if report.get("publication_gate") != "approved":
                continue
            source = report.get("source_text")
            if not isinstance(source, str) or not source.strip():
                self.fail(ticker, "approved report lacks source_text")
                continue
            standard = report.get("research_standard")
            if standard is None:
                old = legacy.get(ticker)
                if not isinstance(old, dict) or old.get("source_sha256") != source_sha256(source):
                    self.fail(ticker, "new or changed approved report requires current research_standard")
                elif old.get("valuation") != valuation_snapshot(records.get(ticker, {})):
                    self.fail(ticker, "legacy valuation changed without current-standard review")
                else:
                    self.legacy.append(ticker)
                    self.warnings.append(f"{ticker}: unchanged legacy; current-standard compliance NOT certified")
                continue
            if not isinstance(standard, dict) or standard.get("version") != STANDARD_VERSION:
                self.fail(ticker, "invalid research_standard version/object")
                continue
            if standard.get("status") == "owner_authorized_uncertified":
                # A separately identified, exact owner-authorized publication.
                # Never report it as compliance with the complete standard.
                try:
                    from audit_hims_owner_release import validate_owner_release
                    validate_owner_release(self.root, report, records.get(ticker, {}))
                except (ValueError, KeyError, OSError, TypeError) as exc:
                    self.fail(ticker, "owner-authorized release rejected: " + str(exc))
                else:
                    self.owner_authorized.append(ticker)
                    self.warnings.append(f"{ticker}: exact owner-authorized publication; formal current-standard certification remains pending")
                continue
            if standard.get("status") not in {"reviewed", "reviewed_with_exceptions"}:
                self.fail(ticker, "approved report lacks a reviewed current-standard status")
            self.framework_content(ticker, report)
            registry, registry_hash = self.read(standard.get("numeric_registry"), ticker)
            coverage, coverage_hash = self.read(standard.get("numeric_coverage"), ticker)
            quality, _ = self.read(standard.get("audit"), ticker)
            record_map = self.registry(ticker, registry)
            self.coverage(ticker, source, coverage, record_map)
            self.quality(ticker, source, quality, registry_hash, coverage_hash, record_map)
            self.current.append(ticker)
        return self.result()

    def result(self) -> dict[str, Any]:
        return {
            "check": "midas_thesis_evidence_contract", "standard_version": STANDARD_VERSION,
            "passed": not self.errors, "current_contract_checked": self.current,
            "legacy_preserved_not_certified": self.legacy,
            "owner_authorized_not_certified": self.owner_authorized,
            "errors": self.errors, "warnings": self.warnings,
            "scope": "Structural bindings, numeric occurrence coverage, evidence fields and declared independent-review records; not an automated scientific or investment opinion.",
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    result = Audit(args.root).run()
    if (args.root / "docs/G05_EDITIONS.json").is_file():
        from thesis_sector import registry
        try:
            result["sector"] = registry(args.root)
        except (ValueError, KeyError, TypeError, OSError, IndexError, AttributeError) as exc:
            result["errors"].append(f"G02.02 · {exc}")
            result["passed"] = False
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
