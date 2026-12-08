#!/usr/bin/env python3
"""Check the exact, owner-authorized HIMS QA12 edition without certifying it.

This one release is an explicit human publication decision. The normal
research-standard contract and its five-gate certification stay unchanged.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

TICKER = "HIMS"
PACKAGE = "research/hims/2026-12-08"
STATUS = "owner_authorized_uncertified"
SOURCE = "293e11401d4a011b263ac59bc7178836d4dd5b4af31807a0065d340c8c34004f"
REVIEWED = "d7c5f226193fbc4d49a427ae092d2d3f4952d82a"
MODEL_TREE = "f4f1af4f779accbdf42238f8226c8625e79c9149"
FIELDS = ("referencePrice","referenceDate","targetDate","bearTarget","baseTarget","bullTarget","bearCagr","baseCagr","bullCagr","priceFor15","currency")
EXPECTED_VALUATION = {"referencePrice":14.87,"referenceDate":"2026-12-04","targetDate":"2031-12-31","bearTarget":1.5372492262158297,"baseTarget":13.765475921153598,"bullTarget":46.43403937520034,"bearCagr":-36.06595228381334,"baseCagr":-1.5098427081898236,"bullCagr":25.16338513219025,"priceFor15":6.77417903921769,"currency":"USD"}
RECEIPTS = {
    "numeric_review_partial.json": "9514c1116a1270ad90cef39602a141527aa96b2de2d499ebe869455ae2a01e31",
    "report_numeric_coverage.partial.json": "33c3993c143387dee655d316cfeccd238704ada7ec7d4b54d00e422c827375d2",
}
PUBLIC_FILES = {
    "numeric_review_partial.json":"HIMS-numeric-evidence.json",
    "report_numeric_coverage.partial.json":"HIMS-numeric-coverage.json",
    "rendered_chart_review.json":"HIMS-chart-review.json",
}

def require(condition, detail):
    if not condition:
        raise ValueError(detail)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def git_hash(kind, raw):
    return hashlib.sha1(kind.encode()+b" "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def read_tree(entries):
    root={}
    for entry in entries:
        path=Path(entry["path"])
        require(not path.is_absolute() and ".." not in path.parts and path.parts, "Unsafe reviewed model path")
        require(entry["mode"]=="100644" and re.fullmatch(r"[a-f0-9]{40}",entry["blob_sha"]), "Invalid reviewed blob")
        node=root
        for part in path.parts[:-1]:
            node=node.setdefault(part,{})
        require(path.name not in node, "Duplicate reviewed path")
        node[path.name]=entry["blob_sha"]
    def hash_node(node):
        encoded=b""
        for name,value in sorted(node.items(),key=lambda x:(x[0]+("/" if isinstance(x[1],dict) else "")).encode()):
            directory=isinstance(value,dict)
            sha=hash_node(value) if directory else value
            encoded+=(b"40000 " if directory else b"100644 ")+name.encode()+b"\0"+bytes.fromhex(sha)
        return git_hash("tree",encoded)
    return hash_node(root)

def validate_owner_release(root, report, row):
    root=Path(root)
    standard=report.get("research_standard",{})
    require(report.get("ticker")==TICKER and standard.get("status")==STATUS,"Only the exact HIMS owner-authorized edition is admitted")
    require(standard.get("owner_release")==PACKAGE+"/OWNER_RELEASE.json","Missing exact owner approval path")
    require(digest(report["source_text"].encode())==SOURCE,"Source changed after owner approval")
    require({k:row.get(k) for k in FIELDS}==EXPECTED_VALUATION,"Valuation changed after owner approval")
    require(row.get("thesisStatus")=="QA12 · PUBLICACIÓN AUTORIZADA · CERTIFICACIÓN PENDIENTE","Publication must disclose certification pending")
    approval=json.loads((root/PACKAGE/"OWNER_RELEASE.json").read_text())
    require(approval.get("schema")=="hims_qa12_owner_authorized_edition_v1" and approval.get("ticker")==TICKER,"Approval identity mismatch")
    require(approval.get("version")==report.get("version") and approval.get("source_sha256")==SOURCE and approval.get("reviewed_commit")==REVIEWED,"Approval not bound to exact version")
    require(approval.get("owner_statement")=="Yo la apruebo como revisor independiente, publicala" and approval.get("authorization")=="approved_for_publication","No explicit owner authorization")
    require(approval.get("reviewer_role")=="Propietario del proyecto, que se declara revisor independiente" and approval.get("report_author")=="Agente analista","Owner and author distinction missing")
    require(approval.get("certification_status")==STATUS and approval.get("material_semantic_registry_complete") is False and approval.get("independent_gate_verdicts_documented")==0,"Do not misrepresent global approval as completed certification")
    require(approval.get("valuation")==EXPECTED_VALUATION and bool(approval.get("limitations")),"Missing scope or limits")
    entries=approval["reviewed_model_files"]
    require(approval.get("reviewed_model_tree")==MODEL_TREE and read_tree(entries)==MODEL_TREE,"Reviewed model tree differs")
    for item in entries:
        path=root/PACKAGE/item["path"]
        require(path.is_file() and git_hash("blob",path.read_bytes())==item["blob_sha"],"Reviewed model or author audit changed: "+item["path"])
    previous=approval["prior_author_review"]
    require(previous["run_id"]==48116396706 and previous["artifact_id"]==16192179924,"Wrong author review artifact")
    require(previous["numeric_receipt_sha256"]==RECEIPTS["numeric_review_partial.json"] and previous["coverage_receipt_sha256"]==RECEIPTS["report_numeric_coverage.partial.json"],"Prior author receipt identity mismatch")
    return approval

def package_evidence(root, dist):
    from private_disclosure import configured_terms, contains_private_term
    from audit_thesis_standard import extract_numeric_tokens
    report=next(x for x in json.loads((root/"data/thesis-reports.json").read_text())["reports"] if x["ticker"]==TICKER)
    row=next(x for x in json.loads((root/"data/public-theses.json").read_text())["records"] if x["ticker"]==TICKER)
    approval=validate_owner_release(root,report,row)
    preview=root/"thesis-preview"
    # Exact output bytes of the earlier author audit are regenerated, not presumed.
    for name,expected in RECEIPTS.items():
        require(digest((preview/name).read_bytes())==expected,"Regenerated author receipt differs: "+name)
    num=json.loads((preview/"numeric_review_partial.json").read_text())
    cov=json.loads((preview/"report_numeric_coverage.partial.json").read_text())
    chart=json.loads((preview/"rendered_chart_review.json").read_text())
    require(num["source_sha256"]==cov["source_sha256"]==SOURCE,"Wrong source in receipts")
    require(num["checked_table_cells"]==num["matched_table_cells"]==len(num["records"])==2458 and not num["mismatches"],"Numeric reconciliation incomplete")
    require(num["chart_geometry_checks"]==num["chart_geometry_passed"]==84 and num["catalogue_targets_and_cagrs_reconciled"],"Original chart or target check failed")
    require(cov["occurrences"]==3212 and cov["checked_field_occurrences"]==2493 and cov["structural_occurrences"]==719 and cov["unresolved_occurrences"]==0,"Occurrence coverage incomplete")
    covered={}
    for block in cov["blocks"]:
        require(block["line"] not in covered,"Duplicate occurrence line")
        covered[block["line"]]=[]
        for n in block["numbers"]:
            covered[block["line"]].append(n["raw"])
            require(n["status"] in {"checked_field_binding","verified_fiscal_row_key","structural_metadata","contextual_metadata"},"Unresolved numeric occurrence")
            if n["status"] in {"checked_field_binding","verified_fiscal_row_key"}:
                require(n["checked_record_ids"],"Unbound checked occurrence")
            for ref in n["checked_record_ids"]:
                require(re.fullmatch(r"C[1-9]\d*",ref) and int(ref[1:])<=len(num["records"]),"Invalid author check ID")
    for i,line in enumerate(report["source_text"].splitlines(),1):
        require(covered.get(i,[])==extract_numeric_tokens(line),"Occurrence mismatch at line "+str(i))
    require(chart["checked"]==len(chart["checks"])==64 and chart["html_sha256"]==digest((preview/"HIMS.html").read_bytes()),"Rendered chart receipt not bound to exact HTML")
    pdf=dist/"reports/HIMS.pdf"
    require(pdf.is_file() and pdf.stat().st_size>8000,"Published mirror PDF missing")
    terms=configured_terms()
    for src,dst in PUBLIC_FILES.items():
        raw=(preview/src).read_text()
        require(not contains_private_term(raw,terms),"Private term in generated evidence")
        require(not re.search(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|-----BEGIN [^-]+PRIVATE KEY-----|github_pat_[A-Za-z0-9_]{20,}|ghp_[A-Za-z0-9]{30,}",raw),"Private or credential-like generated content")
        shutil.copyfile(preview/src,dist/"reports"/dst)
    public_approval=dict(approval)
    public_approval["released_artifact"]={
        "pdf_sha256":digest(pdf.read_bytes()),
        "html_sha256":chart["html_sha256"],
        "numeric_evidence_sha256":RECEIPTS["numeric_review_partial.json"],
        "numeric_coverage_sha256":RECEIPTS["report_numeric_coverage.partial.json"],
        "chart_review_sha256":digest((preview/"rendered_chart_review.json").read_bytes()),
        "publication_status":"owner_authorized_edition_not_full_standard_certification",
    }
    raw=json.dumps(public_approval,ensure_ascii=False,indent=2)+"\n"
    require(not contains_private_term(raw,terms),"Private term in owner release record")
    (dist/"reports/HIMS-approval.json").write_text(raw)
    print("OK: exact owner-authorized HIMS QA12, 3212 occurrences, 2458 author checks, 148 chart checks; not full standard certification")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument("--package",type=Path,required=True)
    opt=parser.parse_args()
    package_evidence(opt.root.resolve(),opt.package.resolve())
if __name__=="__main__":
    main()
