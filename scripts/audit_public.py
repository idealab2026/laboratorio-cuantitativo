#!/usr/bin/env python3
"""Fail-closed allowlisted public build gate for an institutional static research site."""
from pathlib import Path
from html.parser import HTMLParser
import json
import re
import sys
sys.dont_write_bytecode = True
from private_disclosure import configured_terms, contains_private_term
from monthly_journals import monthly_sources

ROOT = Path(__file__).resolve().parents[1]
RELEASE = {"src/theme.js", "src/theme.css", "src/live-session.mjs", "src/original-paper.mjs", "data/original-track-map.json","data/historical-paper-results.csv", "data/historical-paper-curves.csv","index.html", "private-paper.html", "private-theses.html", "src/private-paper.mjs", "src/private-paper-view.mjs", "src/private-theses.mjs", "src/private-theses-view.mjs", "research.html", "styles.css", "favicon.svg", "logo.svg", "src/site.mjs", "src/glossary.mjs", "src/algorithm-detail.mjs", "src/operations-audit.mjs", "src/operation-lots.mjs", "src/metrics.mjs", "src/learning.mjs", "src/learning-view.mjs", "src/paper-methods.mjs", "src/paper-ledger.mjs", "src/competition-roster.mjs", "src/central-roster.mjs", "src/central-candidates.mjs", "src/paper-feed.mjs", "data/demo.json", "data/fx-forecast-ledger.json", "data/sec-filings.json", "data/competition-roster.json", "data/strategy-candidates.json", "data/institutional-paper-feed.json", "data/public-theses.json", "data/public-closes.json", "data/operational-clock.json", "src/public-theses.mjs"}
REPOSITORY = RELEASE | {"tests/live-session.test.mjs", "scripts/private_disclosure.py", "scripts/test_private_disclosure.py", "README.md", "docs/SCIENTIFIC_PARITY.md", "scripts/audit_public.py", "scripts/operational_status.py", "scripts/test_operational_status.py", "scripts/satellite_pilot.py", "scripts/test_satellite_pilot.py", "scripts/build_operations_audit.py", "scripts/test_operations_audit.py", "scripts/build_opening_plan.py", "scripts/test_opening_plan.py", "scripts/build_execution_history.py", "scripts/test_execution_history.py", "docs/RUNBOOK_PRODUCCION.md", ".github/workflows/operational-status.yml", "scripts/refresh_ecb.py", "scripts/test_ecb.py", "scripts/advance_fx.py", "scripts/test_advance_fx.py", "scripts/refresh_sec.py", "scripts/test_sec.py", "scripts/refresh_ecb_yield.py", "scripts/test_ecb_yield.py", "scripts/yahoo_source.py", "scripts/test_yahoo_source.py", "data/universe-xnys.json", "scripts/requirements-yahoo.txt", "data/public-paper-book.json", "scripts/public_market_runner.py", "scripts/test_public_market_runner.py", "scripts/classic_503.py", "scripts/test_classic_503.py", "scripts/classic_503_book.py", "scripts/test_classic_503_book.py", "scripts/monthly_selection.py", "scripts/test_monthly_selection.py", "scripts/monthly_paper.py", "scripts/test_monthly_paper.py", "scripts/monthly_factors.py", "scripts/test_monthly_factors.py", "scripts/weekly_selection.py", "scripts/test_weekly_selection.py", "scripts/weekly_baselines.py", "scripts/test_weekly_baselines.py", "scripts/weekly_models.py", "scripts/test_weekly_models.py", "scripts/weekly_lightgbm.py", "scripts/test_weekly_lightgbm.py", "scripts/weekly_lstm.py", "scripts/test_weekly_lstm.py", "scripts/lstm_walkforward.py", "scripts/test_lstm_walkforward.py", "scripts/requirements-research.txt", "data/monthly-paper-book.json", "data/classic-503-book.json", ".github/workflows/public-market.yml", "scripts/paper_feed.py", "scripts/test_paper_feed.py", "tests/metrics.test.mjs", "tests/learning.test.mjs", "tests/paper-methods.test.mjs", "tests/paper-ledger.test.mjs", "tests/competition-roster.test.mjs", "tests/central-roster.test.mjs", "tests/central-candidates.test.mjs", "tests/algorithm-detail.test.mjs", "tests/operation-lots.test.mjs", "tests/paper-feed.test.mjs", "tests/private-paper.test.mjs", "tests/private-theses.test.mjs", "scripts/forward_open_il039.py", "scripts/test_forward_open_il039.py", ".github/workflows/operational-clock.yml", "scripts/operational_clock.py", "scripts/test_operational_clock.py", "scripts/native_forward_settlement.py", "scripts/test_native_forward_settlement.py", ".github/workflows/pages.yml", ".github/workflows/fx-ledger.yml", ".github/workflows/sec-filings.yml"}
# Institutionally reviewed web/PDF research templates and their source manifest.
REPOSITORY |= {"scripts/clock_wakeup.py", "scripts/test_clock_wakeup.py"}
REPOSITORY |= {"scripts/intraday_watch.py", "scripts/test_intraday_watch.py"}
REPOSITORY |= {"scripts/clock_guard.py", "scripts/clock_preflight.py", "scripts/test_clock_guard.py"}
REPOSITORY.add("tests/methodology-reader.test.mjs")
REPOSITORY.update({"scripts/thesis_contract.py","scripts/test_thesis_contract.py",
                   "scripts/sync_thesis_framework.mjs","docs/THESIS_HIMS_BINDINGS.json"})
# Immutable print-only snapshot of the reader approved in HIMS 9.4.5.
REPOSITORY.update({"scripts/hims_print_reader_945.mjs", "scripts/thesis_identity.py"})
# Reviewed Mac runner tooling stays in the source repository, outside Pages RELEASE.
REPOSITORY |= {
    "scripts/install_macos_runner.py",
    "scripts/test_install_macos_runner.py",
    "scripts/test_mac_runner_routing.py",
    "docs/MAC_RUNNER.md",
    ".github/workflows/mac_runner_ci.yml",
    ".github/workflows/mac-runner-check.yml",
}
RELEASE |= {"src/thesis-algorithm.mjs", "src/thesis-algorithm.css", "src/thesis-report.mjs", "src/thesis-report.css", "src/thesis-insights.mjs", "src/thesis-source-structure.mjs", "src/thesis-historical-figures.mjs", "data/thesis-reports.json", "src/financial-sankey.mjs", "src/financial-sankey.css", "data/financial-sankeys.json"}
RELEASE |= {"src/assistant-launcher.mjs", "midas-ai/index.html", "midas-ai/style.css", "midas-ai/app.mjs", "midas-ai/retrieval.mjs", "midas-ai/competition.mjs", "midas-ai/worker.mjs"}
RELEASE |= {"src/thesis-economics.mjs", "src/thesis-choice.mjs", "src/thesis-cash.mjs", "src/thesis-reader.css", "src/thesis-reader.mjs"}
RELEASE.add("data/provisional-thesis-reports.json")
RELEASE |= {"src/thesis-latex.mjs", "src/vendor/katex-0.19.1.mjs", "src/vendor/katex-LICENSE.txt"}
REPOSITORY |= RELEASE | {"docs/THESIS_94_REVIEWS.json", "tests/thesis-cash.test.mjs", "tests/thesis-algorithm.test.mjs", "tests/financial-sankey.test.mjs", "tests/thesis-report.test.mjs", "tests/thesis-historical-figures.test.mjs", "tests/thesis-source-depth.test.mjs", "scripts/build_thesis_pdfs.py", "scripts/test_thesis_pdf_builder.py"}
REPOSITORY |= {"scripts/adbe_review_math.py", "scripts/test_adbe_review_math.py", "scripts/test_thesis_pdf_mirror.py"}
REPOSITORY |= {"midas-ai/README.md", "midas-ai/retrieval.test.mjs", "midas-ai/package.json", "midas-ai/package-lock.json", "scripts/audit_ai_runtime.py"}
REPOSITORY.add("docs/NAUT_RESEARCH_BRIEF_2026-11-05.md")
# Retain the inactive seed from the superseded single-strategy pilot, but do not publish it.
REPOSITORY |= {"scripts/forward_weekly_ml_settlement.py", "scripts/test_forward_weekly_ml_settlement.py"}
# Internal AHP prospective execution adapter, assertions and scheduled exact-date
# mark workflow. All are repository-only, never copied into static Pages assets.
REPOSITORY |= {
    "tfg_ahp/forward.py",
    "tfg_ahp/recover_outage.py",
    "tfg_ahp/tests/test_recover_outage.py",
    "tfg_ahp/tests/test_run_commit.py",
    "scripts/forward_ahp_settlement.py",
    "scripts/test_forward_ahp_settlement.py",
    ".github/workflows/tfg_ahp_forward_daily.yml",
    "timesfm_strategy/forward_execution.py",
    "scripts/forward_timesfm_settlement.py",
    "scripts/test_forward_timesfm_settlement.py",
    "scripts/forward_genetic_settlement.py",
    "scripts/test_forward_genetic_settlement.py",
}
REPOSITORY |= {"scripts/classic_forward_settlement.py", "scripts/test_classic_forward_settlement.py"}
REPOSITORY.add("data/forward-open-il039.json")
if (ROOT / "forward_open_state/il039-lock.json").is_file():
    REPOSITORY.add("forward_open_state/il039-lock.json")
if (ROOT / "forward_open_state/global-lock.json").is_file():
    REPOSITORY.add("forward_open_state/global-lock.json")
# IL-R003. Only the bounded forward summary is generated for Pages.
REPOSITORY.update("buy_the_dip_global_cycle_v1/" + name for name in (
    "__main__.py", "inputs.py", "model.py", "paper.py", "steo.py", "evidence.py",
    "example.py", "requirements.txt", "README.md", "VALIDACION.md",
    "international.py", "sample.py", "feed.py", "forward.py", "campaign.json", "ledger.json", "reviewed.json",
))
REPOSITORY |= {"scripts/test_global_cycle.py", "scripts/test_global_forward.py", ".github/workflows/il_r003.yml"}
# Review-scoped institutional Debate Alpha code. None enters static Pages RELEASE.
REPOSITORY |= {
    "multi_agent/run.py",
    "multi_agent/diagnose.py",
    "multi_agent/README.md",
    "multi_agent/tests/test_run.py",
    "multi_agent/tests/test_diagnose.py",
    ".github/workflows/multi_agent_paper.yml",
}
# The prospective-only journal is initially absent. Admit its exact owned path
# only once a scheduled source-verified paper run creates it.
if (ROOT / "multi_agent_state/ledger.json").is_file():
    REPOSITORY.add("multi_agent_state/ledger.json")
engine_manifest=ROOT/"data/engine-files.json"
if engine_manifest.exists():
    engine_paths=json.loads(engine_manifest.read_text(encoding="utf8")).get("paths",[])
    if not engine_paths or any(not isinstance(p,str) or p.startswith("/") or ".." in p.split("/") for p in engine_paths):
        raise ValueError("Invalid engine path allowlist")
    REPOSITORY |= set(engine_paths) | {"data/engine-files.json"}
    for directory in ["market_data/snapshots/XNYS","weekly_ml_state/forecasts","weekly_ml_daily_state/forecasts"]:
        REPOSITORY |= {str(p.relative_to(ROOT)) for p in (ROOT/directory).rglob("*.json") if p.is_file()}
# Monthly decisions and reviews go through the full source scan, never RELEASE.
REPOSITORY.update({"scripts/monthly_journals.py", "scripts/test_monthly_journals.py"})
REPOSITORY.update(monthly_sources(ROOT))
# Admit the two dated engine journals to the source audit only. Pages never copies them.
for directory in ("tfg_state/signals", "weekly_ml_state/evaluations"):
    REPOSITORY |= {
        str(path.relative_to(ROOT))
        for path in (ROOT/directory).glob("*.json")
        if path.is_file() and re.fullmatch(r"\d{4}-\d{2}-\d{2}\.json", path.name)
    }
# Buy The Dip semantic reviews are internal machine outputs keyed by exactly
# eleven-character YouTube video IDs. They are never added to RELEASE or dist.
REPOSITORY |= {
    str(p.relative_to(ROOT))
    for p in (ROOT/"buy_the_dip_state/reviews").glob("*.json")
    if p.is_file() and re.fullmatch(r"[A-Za-z0-9_-]{11}\.json", p.name)
}
# Audited operational code, not web-release assets. Only these exact recovery
# files may be present; dynamic globs remain prohibited.
REPOSITORY |= {
    "timesfm_strategy/inactive_recovery.py",
    "timesfm_strategy/tests/test_inactive_recovery.py",
}
# Exact, independent, virtual-capital cohort; no provider data files or credentials.
REPOSITORY |= {"scripts/gs_quant_paper.py", "scripts/test_gs_quant_paper.py",
               "scripts/forward_gs_quant_settlement.py", "scripts/test_forward_gs_quant_settlement.py",
               ".github/workflows/gs_quant_paper.yml", "data/gs-quant-paper.json"}
# Repository-only market source evidence and the pull-request contract check.
# Neither file is included in the static Pages release.
REPOSITORY |= {"market_data/symbol_lifecycle_review.json", "market_data/mktx.py",
               "market_data/cash_rights.py", "market_data/tests/test_cash_rights.py",
               ".github/workflows/market_data_contract_ci.yml",
               "market_data/source_quarantine.json",
               "market_data/tests/test_standalone_entrypoints.py"}
# Exploratory free Sentinel-2 measurements; outputs are not signals or a Pages asset.
REPOSITORY |= {"scripts/sentinel_port_pilot.py", "scripts/test_sentinel_port_pilot.py",
               "scripts/sentinel_port_evaluation.py", "scripts/test_sentinel_port_evaluation.py"}
# Repository-only backup for the pre-opening operator; never a Pages asset.
REPOSITORY |= {"scripts/preopen_clock_backup.py", "scripts/test_preopen_clock_backup.py",
               ".github/workflows/preopen-clock-backup.yml"}
# Reviewed cash-merger reconciliation and its tests are repository-only.
REPOSITORY |= {"classic_sp500/ichimoku.py", "classic_sp500/tests/test_ichimoku.py"}
REPOSITORY |= {"classic_sp500/cash_merger_recovery.py",
               "classic_sp500/tests/test_cash_merger_recovery.py"}
# Exact thesis-standard review files, repository-only. The privacy scan still
# applies to every file; none are added to RELEASE or exempted from review.
REPOSITORY |= {
    ".github/workflows/thesis-preview.yml",
    "AGENTS.md",
    "data/thesis-standard-legacy.json",
    "docs/THESIS_ARTIFACT_TEMPLATE.md",
    "docs/THESIS_REPORT_STANDARD.md",
    "docs/THESIS_RESEARCH_PROTOCOL.md",
    "research/hims/2026-12-08/ARITHMETIC_REVIEW_RECEIPT.json",
    "research/hims/2026-12-08/README.md",
    "research/hims/2026-12-08/audit_numeric_tables.py",
    "research/hims/2026-12-08/audit_rendered_charts.py",
    "research/hims/2026-12-08/management_source_inputs.json",
    "research/hims/2026-12-08/management_detail_inputs.json",
    "research/hims/2026-12-08/audit_management_detail.py",
    "research/hims/2026-12-08/audit_remaining_narrative.py",
    "research/hims/2026-12-08/supplemental_source_inputs.json",
    "research/hims/2026-12-08/figure_source_inputs.json",
    "research/hims/2026-12-08/expected_valuation.json",
    "research/hims/2026-12-08/model/dcf/basis/dcf_fade.py",
    "research/hims/2026-12-08/model/dcf/basis/model.py",
    "research/hims/2026-12-08/model/dcf/basis/model_inputs.json",
    "research/hims/2026-12-08/model/dcf/reverse_model.py",
    "research/hims/2026-12-08/model/qa10/basis/history_inputs.json",
    "research/hims/2026-12-08/model/qa10/basis/independent_dcf_control.json",
    "research/hims/2026-12-08/model/qa10/basis/model.py",
    "research/hims/2026-12-08/model/qa10/basis/model_inputs.json",
    "research/hims/2026-12-08/model/qa10/basis/normalization_inputs.json",
    "research/hims/2026-12-08/model/qa10/basis/peer_inputs.json",
    "research/hims/2026-12-08/model/qa10/basis/peer_ttm_comparison.json",
    "research/hims/2026-12-08/model/qa10/build_qa10_convertible_controls.py",
    "research/hims/2026-12-08/model/qa10/build_quantitative_closure.py",
    "research/hims/2026-12-08/model/qa11/INPUT_EVIDENCE.md",
    "research/hims/2026-12-08/model/qa11/basis/bear_unfunded_residual.json",
    "research/hims/2026-12-08/model/qa11/basis/final_candidate_complete_scenarios.csv",
    "research/hims/2026-12-08/model/qa11/basis/model_inputs.json",
    "research/hims/2026-12-08/model/qa11/basis/normalized_historical_statistics.json",
    "research/hims/2026-12-08/model/qa11/basis/qa10_model.py",
    "research/hims/2026-12-08/model/qa11/build_continuity.py",
    "research/hims/2026-12-08/model/qa11/continuity_inputs.json",
    "research/hims/2026-12-08/report_numeric_inventory.json",
    "research/hims/2026-12-08/reproduce_all.py",
    "research/hims/2026-12-08/tweet_calculations.json",
    "research/hims/2026-12-08/tweet_calculations.py",
    "scripts/audit_thesis_standard.py",
    "scripts/audit_hims_owner_release.py",
    "research/hims/2026-12-08/OWNER_RELEASE.json",
    "scripts/test_thesis_standard.py",
}

issues = []
from audit_hims_complete_release import assets as hims_assets, INDEX as HIMS_INDEX

REPOSITORY |= {"scripts/audit_hims_complete_release.py", "scripts/hims_current.mjs",
               "scripts/hims_sources.mjs", "scripts/hims_originals.json"}
if (ROOT / HIMS_INDEX).is_file():
    try:
        index, package_paths = hims_assets(ROOT)
        REPOSITORY.update(package_paths)
    except (OSError, ValueError, TypeError, KeyError) as error:
        issues.append("Unreadable HIMS reviewed assets: " + str(error))
try:
    private_terms = configured_terms()
except ValueError as error:
    issues.append(str(error))
    private_terms = ()
files = {str(p.relative_to(ROOT)) for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts}
REPOSITORY.update({"docs/G05_EDITIONS.json", "scripts/g05_editorial.py",
                   "scripts/g05_reader.py", "scripts/test_g05_editorial.py", "scripts/midas_sankey.py"})
REPOSITORY.update({"scripts/package_duol_review.py", "research/duol/2026-12-20/index.html"})
REPOSITORY.add("scripts/package_6324.py")
REPOSITORY.update("research/6324/2026-12-29/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json", "reproducir.py"
))
REPOSITORY.add("scripts/package_asts.py")
REPOSITORY.update("research/asts/2026-12-29/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.add("scripts/package_aep.py")
REPOSITORY.update("research/aep/2026-12-31/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.add("scripts/package_cms.py")
REPOSITORY.update("research/cms/2026-12-31/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.update({"scripts/thesis_finite.py", "scripts/thesis_runoff.py", "scripts/test_thesis_finite.py"})
REPOSITORY.add("scripts/package_xe.py")
REPOSITORY.update("research/xe/2026-12-31/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.add("scripts/package_dte.py")
REPOSITORY.update("research/dte/2026-12-31/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.add("scripts/package_moog.py")
REPOSITORY.update("research/mog-a/2026-12-31/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.add("scripts/package_fe.py")
REPOSITORY.update("research/fe/2026-12-31/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.add("scripts/package_vst.py")
REPOSITORY.update("research/vst/2026-12-29/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.add("scripts/package_vist.py")
REPOSITORY.update("research/vist/2026-12-30/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.add("scripts/package_6268.py")
REPOSITORY.update("research/6268/2026-12-29/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.add("scripts/package_zeg.py")
REPOSITORY.update("research/zeg/2026-12-30/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json", "ZEG.L.csv", "serie.json"
))
REPOSITORY.add("scripts/package_mp.py")
REPOSITORY.update("research/mp/2026-12-30/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.add("scripts/package_novt.py")
REPOSITORY.update("research/novt/2026-12-29/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.add("scripts/package_sym.py")
REPOSITORY.update("research/sym/2026-12-29/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json", "reproducir.py"
))
REPOSITORY.add("scripts/package_acs.py")
REPOSITORY.update("research/acs/2026-12-28/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.add("scripts/package_cat.py")
REPOSITORY.update("research/cat/2026-12-28/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.add("scripts/package_net.py")
REPOSITORY.update("research/net/2026-12-28/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.add("scripts/package_nvda.py")
REPOSITORY.update("research/nvda/2026-12-28/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.add("scripts/package_nflx.py")
REPOSITORY.update("research/nflx/2026-12-28/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.update("research/duol/2026-12-28/" + name for name in (
    "index.html", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.update({"scripts/package_meta.py", "scripts/meta_sources.mjs"})
REPOSITORY.update("research/meta/2026-12-20/" + name for name in (
    "index.html", "modelo.py", "mercado.py", "credito.json", "observado.json", "entrega.json", "revision.json"
))
REPOSITORY.update({"scripts/package_msft.py", "scripts/msft_sources.mjs"})
REPOSITORY.update("research/msft/2026-12-15/" + name for name in (
    "index.html", "modelo.py", "estres.py", "mercado.py", "hipotesis.json", "observado.json", "entrega.json", "revision.json"
))
REPOSITORY.add("scripts/package_amzn.py")
AMZN_FILES = (
    "entrega.json",
    "escenarios.csv",
    "index.html",
    "registro.json",
    "replica/LEEME.md",
    "replica/Modelo/calendario.py",
    "replica/Modelo/comparables.json",
    "replica/Modelo/contrastes.py",
    "replica/Modelo/datos.json",
    "replica/Modelo/ensayos.py",
    "replica/Modelo/escenarios.csv",
    "replica/Modelo/escenarios.json",
    "replica/Modelo/motor.py",
    "replica/Modelo/registro_motor.json",
    "replica/Modelo/series.json",
    "replica/Modelo/sesiones.csv",
    "replica/Modelo/tablas.json",
    "replica/Modelo/vencimientos.csv",
    "replica/Método/previo.md",
    "replica/Método/selector.py",
    "revision.json",
)
REPOSITORY.update("research/amzn/2026-12-21/" + name for name in AMZN_FILES)
AMZN_REVISIONS = AMZN_FILES + (
    "replica/Modelo/contraste7.py", "replica/Modelo/contraste7.json",
    "replica/Modelo/errores947.py", "replica/Modelo/errores947.json",
    "replica/Modelo/crecimiento.py", "replica/Modelo/calculos.json",
    "replica/Método/decision947.txt", "calculos.json",
)
for amzn_revision in ("2026-12-21-r7", "2026-12-21-r8"):
    REPOSITORY.update(f"research/amzn/{amzn_revision}/" + name for name in AMZN_REVISIONS)
REPOSITORY.add("scripts/package_adbe.py")
REPOSITORY.update("research/adbe/2026-12-15/" + name for name in (
    "index.html", "modelo.py", "pruebas.py", "datos.json", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.update({"scripts/thesis_sector.py", "scripts/test_thesis_sector.py"})
REPOSITORY.update({"scripts/package_pltr.py", "scripts/thesis_growth.py", "scripts/test_thesis_growth.py"})
REPOSITORY.update({"scripts/thesis_archive.mjs","scripts/thesis_archive.py","scripts/pltr_archive.py",
                   "scripts/test_thesis_archive.py"})
REPOSITORY.update({"scripts/thesis_method.py", "scripts/test_thesis_method.py"})
REPOSITORY.update("research/pltr/2026-12-30-metodo/" + name for name in (
    "index.html", "calculos.html", "calculos.json", "entrega.json", "validacion.json"))
REPOSITORY.update({"scripts/thesis_continuation.py", "scripts/test_thesis_continuation.py"})
REPOSITORY.update("research/pltr/2026-12-30-capital/" + name for name in (
    "index.html", "calculos.html", "calculos.json", "entrega.json", "validacion.json"))
REPOSITORY.update("research/pltr/2026-12-29-continuidad/" + name for name in (
    "index.html", "calculos.html", "calculos.json", "entrega.json", "validacion.json"))
REPOSITORY.update("research/pltr/2026-12-29-sector/" + name for name in (
    "index.html", "calculos.html", "calculos.json", "entrega.json", "validacion.json"))
REPOSITORY.update("research/pltr/2026-12-21-947-archivo/" + name for name in (
    "index.html", "calculos.html", "calculos.json", "entrega.json", "validacion.json"))
REPOSITORY.update("research/pltr/2026-12-21-947/" + name for name in (
    "index.html", "calculos.html", "calculos.json", "entrega.json", "validacion.json"))
REPOSITORY.update("research/pltr/2026-12-15/" + name for name in (
    "index.html", "calculos.html", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.update("research/pltr/2026-12-21/" + name for name in (
    "index.html", "calculos.html", "calculos.json", "entrega.json", "validacion.json"
))
REPOSITORY.update("research/rklb/2026-12-21/" + name for name in (
    "index.html", "entrega.json", "modelo.html", "modelo.json", "calculos.json",
    "resultados.json", "replicar.py", "validacion.json"
))
REPOSITORY.update("research/rklb/2026-12-26/" + name for name in (
    "index.html", "entrega.json", "modelo.html", "modelo.json", "calculos.json",
    "resultados.json", "replicar.py", "validacion.json"
))
REPOSITORY.update("research/rklb/2026-12-27/" + name for name in (
    "index.html", "entrega.json", "modelo.html", "modelo.json", "calculos.json",
    "resultados.json", "replicar.py", "validacion.json"
))
REPOSITORY.add("scripts/package_rklb.py")
REPOSITORY.update("research/rklb-20261215/" + name for name in (
    "destinos.json",
    "dictamen.json",
    "entrega.json",
    "ficha.json",
    "figuras.json",
    "fuentes.json",
    "index.html",
    "informe.json",
    "lectura.json",
    "manifest.json",
    "modelo.html",
    "modelo/9.11_meses.csv",
    "modelo/9.11_rentabilidades.csv",
    "modelo/9.4_estadisticos.json",
    "modelo/9.4_puentes.json",
    "modelo/G03_seleccion_previa.md",
    "modelo/modelo.py",
    "modelo/pares.json",
    "modelo/pruebas.py",
    "modelo/replicar.py",
    "numeros.json",
    "pruebas-nativas.json",
    "registro-ficha.json",
    "registro.json",
    "resultados/9.10_complementos.csv",
    "resultados/9.10_pruebas.csv",
    "resultados/9.10_tasas.csv",
    "resultados/9.11_jensen.csv",
    "resultados/9.11_ventanas.csv",
    "resultados/9.1_direccion.csv",
    "resultados/9.1_efecto.csv",
    "resultados/9.1_pasos.csv",
    "resultados/9.2_actividad.csv",
    "resultados/9.3_mensual.csv",
    "resultados/9.4_duracion.csv",
    "resultados/9.4_historico.csv",
    "resultados/9.4_inversa.csv",
    "resultados/9.4_referencias.csv",
    "resultados/9.6_activos.csv",
    "resultados/9.7_laboratorio.csv",
    "revisiones.md",
    "tablas.json",
))
if unknown := sorted(files - REPOSITORY):
    issues.append("Unapproved additional files: " + str(len(unknown)))
if missing := sorted(REPOSITORY - files):
    issues.append("Missing required files: " + str(len(missing)))

class Links(HTMLParser):
    def __init__(self): super().__init__(); self.references=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag in ("a","link","img","script"):
            u=a.get("href") or a.get("src")
            if u: self.references.append(u)
for page in ("index.html", "research.html", "private-paper.html", "private-theses.html", "midas-ai/index.html"):
 if not (ROOT/page).exists(): continue
 links=Links()
 links.feed((ROOT/page).read_text(encoding="utf8"))
 for url in links.references:
        if url.startswith("#"): continue
        if url.startswith("https://"):
            if not (url.startswith("https://idealab2026.github.io/") or url.startswith("https://github.com/idealab2026/")):
                issues.append("Non-institutional external link")
        elif url.startswith("./"):
            local_path, separator, query = url[2:].partition("?")
            if page == "midas-ai/index.html": local_path = "midas-ai/" + local_path
            if local_path not in RELEASE or (separator and not (re.fullmatch(r"v=[a-f0-9]{12}", query) or local_path == "index.html" and query in {"view=competition", "view=theses"})):
                issues.append("Dependency not on release allowlist")
        else: issues.append("Unexpected link or source type")
for path in sorted(files):
    if path not in REPOSITORY: continue
    source=(ROOT/path).read_text(encoding="utf8")
    if contains_private_term(path+"\n"+source, private_terms):
        issues.append("Private disclosure guard rejected repository content in "+path)
    if path in RELEASE or path == "README.md" or path.startswith("docs/"):
        if re.search(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",source):
            issues.append("Email address found in public content")
    if path in RELEASE or path == "README.md" or path.startswith("docs/"):
        if re.search(r"\bTF[GM]\b|\bpersonal_[a-z0-9_]+\b", source, re.I):
            issues.append("Noninstitutional origin label found in public output")
    if re.search(r"-----BEGIN [^-]+PRIVATE KEY-----|github_pat_[A-Za-z0-9_]{20,}|ghp_[A-Za-z0-9]{30,}",source):
        issues.append("Credential-like content")
    if re.search(r"https?://(?:localhost|127\.0\.0\.1|[^\s/]*\.workers\.dev)",source,re.I):
        issues.append("Unexpected local or backend reference")
sample=ROOT/"data/demo.json"
if sample.exists():
    try:
        demo = json.loads(sample.read_text(encoding="utf8"))
        if demo.get("meta",{}).get("data_class")!="synthetic":
            issues.append("Dataset not admitted for a public synthetic demonstration")
        admitted = {"MSFT": "https://www.microsoft.com/investor/reports/ar26/index.html",
                    "RKLB": "https://investors.rocketlabcorp.com/resources/investor-faqs"}
        catalog = demo.get("issuerCatalog", {})
        issuers = catalog.get("issuers", [])
        if {x.get("ticker") for x in issuers} != set(admitted) or len(issuers) != len(admitted):
            issues.append("Issuer cohort has not passed independent admission")
        for issuer in issuers:
            if issuer.get("admission", {}).get("primary_source") != admitted.get(issuer.get("ticker")):
                issues.append("Issuer lacks independently reviewed primary evidence")
    except (OSError,ValueError):
        issues.append("Invalid dataset")
publication=ROOT/"data/public-theses.json"
if publication.exists():
    try:
        text=publication.read_text(encoding="utf-8")
        doc=json.loads(text)
        if doc.get("schema") != "midas_public_theses_v1" or doc.get("data_class") != "author_approved_public_research_snapshot" or not isinstance(doc.get("records"), list) or len(doc["records"]) != 30:
            issues.append("Unapproved thesis publication contract")
        if re.search(r"https?://|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|personal_[a-z0-9_]+",text,re.I):
            issues.append("Private links or origins in thesis publication")
        # Study references cannot override dossiers or contain unreviewed valuations.
        dossiers={r["ticker"] for r in doc["records"]}
        study_list=doc.get("study_list", [])
        if not isinstance(study_list,list) or len(study_list)>1000:
            raise ValueError("Invalid study list")
        study_ids=set()
        for item in study_list:
            if not isinstance(item,dict) or not re.fullmatch(r"[A-Z0-9]{1,8}(?:\.[A-Z]{1,3})?",str(item.get("ticker",""))):
                raise ValueError("Invalid study identity")
            symbol=item["ticker"]
            fields={"ticker"} if symbol in dossiers else {"ticker", "company", "market"}
            if symbol in study_ids or set(item)!=fields or not all(isinstance(v,str) and v.strip() and len(v)<=100 and not re.search(r"[<>@\x00-\x1f]",v) for v in item.values()):
                raise ValueError("Invalid study fields")
            study_ids.add(symbol)
        # Only the owner-authorized document titles and individual Drive file IDs may
        # sit in this inventory. The research records keep their existing link ban.
        inventory = doc["official_documents"]
        if set(inventory) != {"as_of", "records"} or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", inventory["as_of"]):
            raise ValueError("Invalid archive date")
        by_issuer = inventory["records"]
        if not isinstance(by_issuer, dict) or set(by_issuer) - {row["ticker"] for row in doc["records"]}:
            raise ValueError("Unknown issuer in official document inventory")
        archive_ids = set()
        variant_ids = set()
        for documents in by_issuer.values():
            if not isinstance(documents, list) or len(documents) > 500:
                raise ValueError("Invalid document list")
            seen = set()
            for item in documents:
                if not {"title", "drive_id"} <= set(item) or set(item) - {"title", "drive_id", "format", "pdf_drive_id", "txt_drive_id", "csv_drive_id", "zip_drive_id", "pdf_kind"} or not re.fullmatch(r"[^@<>\x00-\x1f]{1,180}", item["title"]) or not item["title"].strip():
                    raise ValueError("Invalid title or fields in official document inventory")
                document_id = item["drive_id"]
                if not re.fullmatch(r"[A-Za-z0-9_-]{20,100}", document_id) or document_id in seen:
                    raise ValueError("Invalid or duplicate Drive file ID")
                if "format" in item and item["format"] not in ("pdf", "html", "txt", "json", "csv", "zip"):
                    raise ValueError("Invalid document format")
                for field, base_format in (("pdf_drive_id", "html"), ("txt_drive_id", "html"), ("csv_drive_id", "json"), ("zip_drive_id", "html")):
                    if field not in item:
                        continue
                    variant = item[field]
                    if item.get("format") != base_format or not re.fullmatch(r"[A-Za-z0-9_-]{20,100}", variant) or variant in variant_ids:
                        raise ValueError("Invalid document representation")
                    variant_ids.add(variant)
                if "pdf_kind" in item and (item["pdf_kind"] not in ("extract", "ir") or "pdf_drive_id" not in item):
                    raise ValueError("Invalid PDF provenance")
                seen.add(document_id)
                archive_ids.add(document_id)
        if variant_ids & archive_ids:
            raise ValueError("Document representation duplicates an original")
        types = doc["official_document_types"]
        document_types = {"quarterly", "annual", "half-year", "transcript", "earnings", "presentation", "contract", "market", "peer", "other"}
        if not isinstance(types, dict) or set(types) != archive_ids or any(t not in document_types for t in types.values()):
            raise ValueError("Invalid official document categories")
    except (OSError, ValueError, TypeError, KeyError):
        issues.append("Unreadable thesis publication or unsafe official document inventory")
report_manifest=ROOT/"data/thesis-reports.json"
if report_manifest.exists():
    try:
        doc=json.loads(report_manifest.read_text(encoding="utf8"))
        rows=doc.get("reports",[])
        if doc.get("schema")!="midas_canonical_web_reports_v1" or not isinstance(rows,list) or len(rows)>25:
            issues.append("Canonical thesis publication contract invalid")
        else:
            symbols=set()
            for entry in rows:
                symbol=entry.get("ticker","")
                body=entry.get("source_text","")
                if symbol in symbols or not re.fullmatch(r"[A-Z0-9]{1,8}(?:\.[A-Z]{1,3})?",symbol) or entry.get("publication_gate")!="approved" or not isinstance(body,str) or not 500<=len(body)<=180000 or re.search(r"https?://|personal_[a-z0-9_]+|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",body,re.I):
                    issues.append("Unreviewed or unsafe corporate report")
                symbols.add(symbol)
    except (OSError,ValueError,TypeError,AttributeError):
        issues.append("Unreadable canonical report manifest")
try:
    thesis_doc=json.loads((ROOT/"data/public-theses.json").read_text(encoding="utf8"))
    canonical_doc=json.loads((ROOT/"data/thesis-reports.json").read_text(encoding="utf8"))
    provisional_doc=json.loads((ROOT/"data/provisional-thesis-reports.json").read_text(encoding="utf8"))
    rows={x["ticker"]:x for x in thesis_doc["records"]}
    canonical={x["ticker"] for x in canonical_doc["reports"]}; seen=set()
    if provisional_doc.get("schema")!="midas_provisional_web_reports_v1" or not isinstance(provisional_doc.get("reports"),list) or len(provisional_doc["reports"])>25: raise ValueError("Invalid manifest")
    for entry in provisional_doc["reports"]:
        symbol=entry.get("ticker",""); row=rows.get(symbol); body=entry.get("source_text")
        fields=("bearTarget","baseTarget","bullTarget","bearCagr","baseCagr","bullCagr","priceFor15")
        if entry.get("format") == "epigraph_progress_v1":
            from audit_thesis_standard import validate_epigraph_progress
            if not row or symbol in canonical or symbol in seen: raise ValueError("Unsafe progressive identity")
            validate_epigraph_progress(entry,row)
            seen.add(symbol)
            continue
        if not row or symbol in canonical or symbol in seen or entry.get("publication_gate")!="pending" or entry.get("gate_status")!="2/5" or "PROVISIONAL" not in row.get("thesisStatus","") or any(row.get(k) is not None for k in fields) or not isinstance(body,str) or not 500<=len(body)<=20000 or re.search(r"https?://|personal_[a-z0-9_]+|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",json.dumps(entry),re.I): raise ValueError("Unsafe report")
        seen.add(symbol)
except (OSError,ValueError,TypeError,AttributeError,KeyError):
    issues.append("Unsafe provisional research manifest")
if issues:
    print("PUBLIC RELEASE REJECTED:",*sorted(set(issues)),sep="\n- ")
    sys.exit(1)
print("OK: allowlist, source scanning, institutional links and synthetic demonstration")
