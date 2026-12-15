#!/usr/bin/env python3
"""Meaningful rejection tests for the publication evidence contract."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import tempfile
import unittest

from audit_thesis_standard import Audit, extract_numeric_tokens, sha256_bytes, source_sha256, valuation_snapshot, load_thesis_framework


class ThesisEvidenceContractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        framework = load_thesis_framework()
        self.source = "Dato: 10. Resultado: 20.\n"
        for sid, title in framework["sections"]:
            if sid != "summary":
                self.source += "\n" + title + "\n"
            for subtitle in framework["subsections"][sid]:
                self.source += "### " + subtitle + "\nContenido documentado.\n"

        self.registry = {
            "schema_version": 1, "units": "USD millions unless stated",
            "sources": [{"id": "S", "url": "https://example.test/filing", "locator": "Table: income statement"}],
            "records": [
                {"id": "F", "kind": "reported_fact", "value": 10, "unit": "USDm", "status": "sourced", "source_refs": ["S"]},
                {"id": "TWO", "kind": "method_constant", "value": 2, "unit": "factor", "status": "documented", "reason": "Explicit test scaling factor"},
                {"id": "C", "kind": "calculated", "value": 20, "unit": "USDm", "status": "reproduced", "formula": "F * TWO", "operands": ["F", "TWO"]},
            ], "gaps": [],
        }
        self.coverage = {
            "schema_version": 1, "source_sha256": source_sha256(self.source),
            "blocks": [{"start_line": 1, "end_line": 1, "kind": "economic", "record_ids": ["F", "C"],
                        "reason": "Fact and derived result", "numbers": [{"raw": "10", "record_ids": ["F"]}, {"raw": "20", "record_ids": ["C"]}]}],
        }
        self.report = {"ticker": "EX", "publication_gate": "approved", "source_text": self.source,
                       "research_standard": {"version": "2026-12-08", "status": "reviewed_with_exceptions",
                                             "numeric_registry": "research/numbers.json", "numeric_coverage": "research/coverage.json", "audit": "research/review.json"}}
        self.watch = {"ticker": "EX", "referencePrice": 10, "currency": "USD"}
        self.legacy = {"schema": "midas_thesis_standard_legacy_v1", "reports": {}}
        self.report["framework_version"] = framework["version"]
        self.report["section_layout"] = framework["sections"][1:]
        self.quality = {
            "framework_coverage": {
                "direction_review": {
                    "sources": dict.fromkeys(["initial","latest","outturn","strategy","scope"],"S"),
                    "verdict": {k: {"finding":"neutral","evidence":"S","effect":"Maintain volume"}
                                for k in ("annual","long_term","bias","current","both_sides","reservations","decision")},
                    "last_in_66": True, "reference":10,"years":5,"order":"volume then cost",
                    "counterfactual":"constant expense","bridge":"claims","constants":"rates","reputation_premium":0,
                    "path":[dict(kind=kind, driver="volume",reason="contract",sales=50,gross=.4,ebit=.1,
                                 flow=5,raised=0,shares=0,total=5,multiple=p,price=p,cagr=(p/10)**.2-1,
                                 entry=p/1.15**5,feasible=True) for kind,p in (("control",9),("base",10))],
                    "probes":dict(empty_method=True,missing=True,nonpositive=True,history=True,funding=True,
                                  eligibility=True,dilution=True,restore=True,sales=[9,11],margin=[9,11],cost=[11,9],rate=[11,9]),
                    "native":dict(mime="application/vnd.google-apps.spreadsheet",locale="es_ES",recalc="ON_CHANGE",
                                  errors=0,missing=0,cells=120,conditional=1,protectedRanges=1,series=[[2] for _ in range(7)],
                                  ownerOnly=True,native=True,denied=True,master_copy=True,receipt="a"*64,destination="b"*64),
                    "parity":dict.fromkeys(["model","sheets","web","pdf","tracking"],10)},
                "plan_review": {**{k:"research/review-evidence.md" for k in ("history","scope","cause","countercase","delivery")},
                    "eligible":True,"goals":[{"id":"S","source":"S","period":"2030","unit":"M","target":50,"base":49,
                     "movements":[{"id":"S1","amount":-1,"support":"mix","challenge":"productivity","review":"volume","formula":"volume * unit cost"}],
                     "up":[10,11],"down":[10,9]}]},
                "operating_review": {**{k:"research/review-evidence.md" for k in ("forecast_errors","perimeter","commercial_unit","margin_causes","funding_timeline","strategic_case","transition","adversarial","delivery")}, "perturbations":{"guidance":[8,9],"customers":[8,10],"costs":[8,7],"prior_target":[8,8]}},
                "cash_review": {**{k:"research/review-evidence.md" for k in ('timing', 'reconciliation', 'sample', 'divergence', 'terminal_choice', 'countercase', 'double_count', 'delivery', 'selection_inputs', 'persistence_evidence', 'economic_bridge', 'independence_test')}, "sensitivity_refs": ['selected', 'current', 'median', 'mean', 'peers', 'down20', 'up20']},
                "version": framework["version"],
                "sections": [row[0] for row in framework["sections"]],
                "subsections": copy.deepcopy(framework["subsections"]),
                "tables": [{"id": row[0], "section": row[1], "subsection": row[3], "columns": list(row[4]),
                            "status": "rendered", "web_locator": "#table-"+row[0], "pdf_locator": "p. 1", "source_refs": ["S"]} for row in framework["tables"]],
                "charts": [{"id": row[0], "section": row[1], "subsection": row[3], "status": "rendered",
                            "web_locator": "#chart-"+row[0], "pdf_locator": "p. 1", "source_refs": ["S"]} for row in framework["charts"]],
            },
            "schema_version": 1, "ticker": "EX", "standard_version": "2026-12-08", "report_author": "analyst",
            "source_sha256": source_sha256(self.source), "material_gaps": [],
            "gates": [{"id": f"G0{i}", "status": "approved", "reviewer": "reviewer", "author": "analyst",
                       "scope": "Explicit candidate review", "reviewed_at": "2026-12-08T13:00:00Z", "evidence": ["research/review-evidence.md"]} for i in range(1, 6)],
        }

        from thesis_contract import positions,series_or_columns,digest
        c=self.quality["framework_coverage"]
        c.update(parts=framework["parts"],calculations=framework["calculations"],checks=framework["checks"],rendered={})
        for row in c["charts"]:
            row["series"]=framework["series"][row["id"]]
        for kind in ("chart","table"):
            for row in c[kind+"s"]:
                row["pdf_locator"]="page-1-"+kind+"-"+row["id"]
        for channel in ("web","pdf"):
            entries=[]
            for key,at in positions(framework):
                locator=("#" if channel=="web" else "page-1-")+key.replace(":","-")
                node=dict(key=key,at=at,locator=locator,status="rendered",
                          record_ids=["F","C"],values=[dict(record_id="F",value=10,raw="10"),dict(record_id="C",value=20,raw="20")],
                          text="Dato 10. Cálculo 20.",number_count=2,content_sha256=digest("Dato 10. Cálculo 20."))
                if key.startswith(("table:","chart:")):
                    node["fields"]=series_or_columns(framework,key)
                if channel=="pdf":
                    node["page"]=1
                entries.append(node)
            c["rendered"][channel]=dict(sha256=digest(channel),elements=entries,pages=1)

        from thesis_contract import extraction_binding
        gate=self.quality["gates"][-1]
        path="research/independent-readback.json"
        gate["evidence"].append(path)
        gate["extraction"]={"path":path,"sha256":self.write(path,extraction_binding("EX",framework,c,gate))}

    def write(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        content = (json.dumps(value, ensure_ascii=False) + "\n").encode()
        path.write_bytes(content)
        return sha256_bytes(content)

    def run_audit(self):
        self.quality["numeric_registry_sha256"] = self.write("research/numbers.json", self.registry)
        self.quality["numeric_coverage_sha256"] = self.write("research/coverage.json", self.coverage)
        mh = self.write("research/manifest.json", {"files": []})
        self.quality["model_manifest"] = {"path": "research/manifest.json", "sha256": mh}
        self.write("research/review.json", self.quality)
        evidence = self.root / "research/review-evidence.md"
        evidence.write_text("Independent fixture review of the declared candidate.\n")
        self.write("data/thesis-reports.json", {"reports": [self.report]})
        self.write("data/public-theses.json", {"records": [self.watch]})
        self.write("data/thesis-standard-legacy.json", self.legacy)
        return Audit(self.root).run()

    def assert_rejected(self, fragment):
        result = self.run_audit()
        self.assertFalse(result["passed"])
        self.assertTrue(any(fragment in error for error in result["errors"]), result["errors"])

    def test_valid_contract_is_not_claimed_scientific_validation(self):
        result = self.run_audit()
        self.assertTrue(result["passed"], result["errors"])
        self.assertIn("not an automated scientific", result["scope"])

    def test_fact_without_source_is_rejected(self):
        self.registry["records"][0]["source_refs"] = []
        self.assert_rejected("lacks source")

    def test_external_guidance_requires_source_and_keeps_forecast_kind(self):
        self.registry["records"][0]["kind"] = "management_guidance_point"
        self.assertTrue(self.run_audit()["passed"])
        self.registry["records"][0]["source_refs"] = []
        self.assert_rejected("management guidance lacks source")

    def test_calculation_without_operands_is_rejected(self):
        self.registry["records"][2]["operands"] = []
        self.assert_rejected("lacks operand IDs")

    def test_unknown_dependency_is_rejected(self):
        self.registry["records"][2]["operands"] = ["MISSING"]
        self.assert_rejected("unresolved operand")

    def test_cycle_is_rejected(self):
        self.registry["records"][2]["operands"] = ["C"]
        self.assert_rejected("cyclic numeric dependency")

    def test_nonfinite_number_is_rejected(self):
        self.registry["records"][0]["value"] = float("nan")
        self.assert_rejected("non-finite")

    def test_orphan_numeric_occurrence_is_rejected(self):
        self.coverage["blocks"][0]["numbers"][1]["record_ids"] = []
        self.assert_rejected("orphan numeric occurrence")

    def test_uncovered_numeric_line_is_rejected(self):
        self.report["source_text"] = self.report["source_text"].replace("Dato: 10. Resultado: 20.\n", "Dato: 10. Resultado: 20.\nOtra cifra: 30.\n", 1)
        self.coverage["source_sha256"] = source_sha256(self.report["source_text"])
        self.quality["source_sha256"] = self.coverage["source_sha256"]
        self.assert_rejected("line 2: numeric coverage count 0")

    def test_duplicate_occurrence_cannot_be_omitted(self):
        self.report["source_text"] = "Dato: 10. Otra aparición: 10. Resultado: 20.\n"
        self.coverage["source_sha256"] = source_sha256(self.report["source_text"])
        self.quality["source_sha256"] = self.coverage["source_sha256"]
        self.assert_rejected("multiplicities")

    def test_economic_text_cannot_be_exempted_as_metadata(self):
        self.coverage["blocks"][0]["kind"] = "structural_metadata"
        self.assert_rejected("improperly exempts economic prose")

    def test_author_cannot_approve_own_gate(self):
        self.quality["gates"][2]["reviewer"] = "analyst"
        self.assert_rejected("self approval")

    def test_anonymous_automatic_pass_is_rejected(self):
        del self.quality["gates"][2]["reviewer"]
        self.assert_rejected("reviewer and author must be named")

    def test_missing_review_evidence_is_rejected(self):
        self.quality["gates"][2]["evidence"] = ["research/nonexistent-review.md"]
        self.assert_rejected("evidence file missing")

    def test_gate_order_is_enforced(self):
        self.quality["gates"][0], self.quality["gates"][1] = self.quality["gates"][1], self.quality["gates"][0]
        self.assert_rejected("sequential G01..G05")

    def test_changed_source_requires_new_bound_review(self):
        self.quality["source_sha256"] = "a" * 64
        self.assert_rejected("source_sha256 mismatch")

    def test_new_approved_report_cannot_omit_standard(self):
        self.report.pop("research_standard")
        self.assert_rejected("new or changed approved report")

    def test_owner_authorization_cannot_be_used_for_arbitrary_report(self):
        self.report["research_standard"]["status"] = "owner_authorized_uncertified"
        self.assert_rejected("Only the exact HIMS owner-authorized edition")

    def test_legacy_is_preserved_without_certifying_new_standard(self):
        self.report.pop("research_standard")
        self.legacy["reports"]["EX"] = {"source_sha256": source_sha256(self.source), "valuation": valuation_snapshot(self.watch)}
        result = self.run_audit()
        self.assertTrue(result["passed"], result["errors"])
        self.assertEqual(result["legacy_preserved_not_certified"], ["EX"])
        self.assertEqual(result["current_contract_checked"], [])

    def test_legacy_valuation_mutation_is_rejected(self):
        self.report.pop("research_standard")
        self.legacy["reports"]["EX"] = {"source_sha256": source_sha256(self.source), "valuation": valuation_snapshot(self.watch)}
        self.watch["referencePrice"] = 11
        self.assert_rejected("legacy valuation changed")

    def test_lexical_ids_are_not_financial_numbers(self):
        self.assertEqual(extract_numeric_tokens("GLP-1; Form 10-Q; QA11 [Q3] [A25]. Ingresos: 100; FY2026; 2,5%."), ["100", "2026", "2,5%"])

    def test_full_decimal_precision_is_not_truncated(self):
        self.assertEqual(extract_numeric_tokens("14.8700, 1.5372492262158297 y 500.4215666"), ["14.8700", "1.5372492262158297", "500.4215666"])



    def test_direction_gates_reject_independent_failures(self):
        scope=self.quality["framework_coverage"]
        reference=scope["direction_review"]
        for gate,edit in (("G01",lambda d:d["sources"].pop("latest")),
                          ("G02",lambda d:d.update(last_in_66=False)),
                          ("G02",lambda d:d["verdict"]["annual"].pop("effect")),
                          ("G03",lambda d:d.update(reputation_premium=.1)),
                          ("G03",lambda d:d["path"][1].update(cagr=.3)),
                          ("G04",lambda d:d["path"][0].update(feasible=False)),
                          ("G04",lambda d:d["probes"].update(dilution=False)),
                          ("G04",lambda d:d["probes"].update(margin=[9,10])),
                          ("G05",lambda d:d["native"].update(mime="application/vnd.ms-excel")),
                          ("G05",lambda d:d["native"].update(denied=False)),
                          ("G05",lambda d:d["native"].update(restore=False,errors=1)),
                          ("G05",lambda d:d["parity"].update(pdf=10.02))):
            with self.subTest(gate=gate):
                scope["direction_review"]=copy.deepcopy(reference)
                edit(scope["direction_review"])
                self.assert_rejected(gate+":")
        scope["direction_review"]=reference

    def test_plan_rejects_unreconciled_difference(self):
        self.quality["framework_coverage"]["plan_review"]["goals"][0]["base"]+=1
        self.assert_rejected("unexplained difference against management plan")

    def test_plan_rejects_missing_counterevidence(self):
        del self.quality["framework_coverage"]["plan_review"]["goals"][0]["movements"][0]["challenge"]
        self.assert_rejected("unexplained or duplicate plan movement")

    def test_plan_rejects_one_sided_stress(self):
        self.quality["framework_coverage"]["plan_review"]["goals"][0]["down"]=[9,9]
        self.assert_rejected("missing bidirectional target test")

    def test_plan_rejects_unsubstantiated_bypass(self):
        self.quality["framework_coverage"]["plan_review"]["eligible"]=False
        self.assert_rejected("unsupported departure from management plan")

    def test_operating_review_requires_a_price_effect(self):
        self.quality["framework_coverage"]["operating_review"]["perturbations"]["customers"]=[8,8]
        self.assert_rejected("economic dependency not demonstrated for customers")

    def test_operating_review_rejects_target_dependence(self):
        self.quality["framework_coverage"]["operating_review"]["perturbations"]["prior_target"]=[8,9]
        self.assert_rejected("economic dependency not demonstrated for prior_target")

    def test_cash_gate_requires_countercase(self):
        del self.quality["framework_coverage"]["cash_review"]["countercase"]
        self.assert_rejected("missing cash decision evidence")

    def test_no_inherited_multiple(self):
        for field in ("selection_inputs", "persistence_evidence", "economic_bridge", "independence_test"):
            with self.subTest(field=field):
                proof = self.quality["framework_coverage"]["cash_review"]
                item = proof.pop(field)
                self.assert_rejected("missing cash decision evidence")
                proof[field] = item

    def test_cash_bands_are_mandatory(self):
        self.quality["framework_coverage"]["cash_review"]["sensitivity_refs"].pop()
        self.assert_rejected("incomplete sensitivity references")

    def test_missing_framework_is_rejected(self):
        del self.quality["framework_coverage"]
        self.assert_rejected("framework_coverage version")

    def test_missing_required_chart_is_rejected(self):
        self.quality["framework_coverage"]["charts"].pop()
        self.assert_rejected("required chart catalogue")

    def test_missing_sales_price_chart_is_rejected(self):
        rows = self.quality["framework_coverage"]["charts"]
        rows[:] = [row for row in rows if row["id"] != "sales_price_indexed"]
        self.assert_rejected("required chart catalogue")

    def test_missing_sales_multiple_chart_is_rejected(self):
        rows = self.quality["framework_coverage"]["charts"]
        rows[:] = [row for row in rows if row["id"] != "sales_multiple_overlay"]
        self.assert_rejected("required chart catalogue")

    def test_missing_sales_market_history_is_rejected(self):
        rows = self.quality["framework_coverage"]["tables"]
        rows[:] = [row for row in rows if row["id"] != "sales_market_history"]
        self.assert_rejected("required table catalogue")

    def test_sales_market_history_missing_date_is_rejected(self):
        row = next(row for row in self.quality["framework_coverage"]["tables"] if row["id"] == "sales_market_history")
        row["columns"].remove("Fecha de publicación")
        self.assert_rejected("table sales_market_history lacks required columns")

    def test_sales_chart_wrong_subsection_is_rejected(self):
        row = next(row for row in self.quality["framework_coverage"]["charts"] if row["id"] == "sales_multiple_overlay")
        row["subsection"] = "Valoración por múltiplos"
        self.assert_rejected("chart sales_multiple_overlay has incorrect chapter or subsection")

    def test_historical_framework_is_not_current_certification(self):
        self.report["framework_version"] = "2026-12-08.3"
        self.assert_rejected("does not declare the current framework_version")

    def test_missing_chart_data_is_not_a_pass(self):
        self.quality["framework_coverage"]["charts"][0]["status"] = "missing_data"
        self.assert_rejected("unresolved; no certification")

    def test_missing_pdf_locator_is_rejected(self):
        del self.quality["framework_coverage"]["charts"][0]["pdf_locator"]
        self.assert_rejected("web/PDF locators")

    def test_unauthorized_chart_exception_is_rejected(self):
        self.quality["framework_coverage"]["charts"][0].update(status="owner_exception", reason="No reported segment data")
        self.assert_rejected("express owner authorization")

    def test_current_report_version_is_required(self):
        del self.report["framework_version"]
        self.assert_rejected("does not declare the current framework_version")

    def test_missing_actual_chapter_is_rejected(self):
        self.report["section_layout"].pop()
        self.assert_rejected("current source chapter anchors")

    def test_missing_actual_subheading_is_rejected(self):
        self.report["source_text"] = self.report["source_text"].replace("### Análisis VRIO\n", "", 1)
        self.coverage["source_sha256"] = source_sha256(self.report["source_text"])
        self.quality["source_sha256"] = self.coverage["source_sha256"]
        self.assert_rejected("current source subheadings absent or out of order in internal")

    def test_missing_declared_subheadings_is_rejected(self):
        self.quality["framework_coverage"]["subsections"]["strategy"].pop()
        self.assert_rejected("required thesis subheadings absent")

    def test_missing_peer_management_table_is_rejected(self):
        tables = self.quality["framework_coverage"]["tables"]
        tables[:] = [row for row in tables if row["id"] != "management_peers"]
        self.assert_rejected("required table catalogue")

    def test_missing_individual_management_column_is_rejected(self):
        row = next(row for row in self.quality["framework_coverage"]["tables"] if row["id"] == "management_individual")
        row["columns"].remove("Fecha de nombramiento")
        self.assert_rejected("table management_individual lacks required columns")

    def test_wrong_sankey_subsection_is_rejected(self):
        row = next(row for row in self.quality["framework_coverage"]["charts"] if row["id"] == "business_sankey")
        row["subsection"] = "Productos y servicios"
        self.assert_rejected("chart business_sankey has incorrect chapter or subsection")

    def test_wrong_peer_management_subsection_is_rejected(self):
        row = next(row for row in self.quality["framework_coverage"]["tables"] if row["id"] == "management_peers")
        row["subsection"] = "Análisis individual de los principales directivos"
        self.assert_rejected("table management_peers has incorrect chapter or subsection")

    def test_extra_columns_tables_and_charts_block_g05(self):
        coverage = self.quality["framework_coverage"]
        coverage["tables"][0]["columns"].append("Métrica sectorial adicional")
        location = {"section": "internal", "subsection": "Capacidades técnicas y productivas",
                    "status": "rendered", "web_locator": "#extra", "pdf_locator": "p. 2", "source_refs": ["S"]}
        coverage["tables"].append(dict(location, id="extra_capacity_table", columns=["Capacidad"]))
        coverage["charts"].append(dict(location, id="extra_capacity_chart"))
        self.assert_rejected("required table catalogue")

    def test_extra_column_blocks_g05(self):
        self.quality["framework_coverage"]["tables"][0]["columns"].append("Extra")
        self.assert_rejected("lacks required columns")

    def test_pasted_text_cannot_stand_in_for_an_independent_readback(self):
        del self.quality["gates"][-1]["extraction"]
        self.assert_rejected("missing independent extraction")

    def test_receipt_must_be_for_that_pdf(self):
        self.quality["framework_coverage"]["rendered"]["pdf"]["sha256"]="a"*64
        self.assert_rejected("independent extraction does not match")

    def test_number_count_cannot_be_waived_by_the_author(self):
        for item in self.quality["framework_coverage"]["rendered"].values():
            item["elements"][1].update(values=[],number_count=0)
        self.assert_rejected("cobertura numérica")

    def test_wrong_series(self):
        self.quality["framework_coverage"]["charts"][0]["series"]=["another series"]
        self.assert_rejected("incorrect series")

    def test_missing_part(self):
        del self.quality["framework_coverage"]["parts"]["9.10.3"]
        self.assert_rejected("faltan subepígrafes")

    def test_pdf_extra(self):
        elements=self.quality["framework_coverage"]["rendered"]["pdf"]["elements"]
        elements.append(elements[-1])
        self.assert_rejected("elementos ausentes")

    def test_no_application_must_remain_visible(self):
        self.quality["framework_coverage"]["tables"][0].update(status="not_applicable")
        self.assert_rejected("visible reason")

    def test_owner_exception_must_be_in_the_reviewed_contract(self):
        self.quality["framework_coverage"]["tables"][0].update(status="owner_exception",
            reason="Company does not use this indicator",owner_approval="https://example.test/claim")
        self.assert_rejected("contradicción")

    def test_chapter_order_is_required(self):
        self.quality["framework_coverage"]["sections"].reverse()
        self.assert_rejected("chapters absent or out of order")


if __name__ == "__main__":
    unittest.main()
