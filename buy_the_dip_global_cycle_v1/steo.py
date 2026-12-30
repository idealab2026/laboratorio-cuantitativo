"""Offline US refining pilot. Recognized EIA releases only, no forward projections."""

from __future__ import annotations

import calendar
import hashlib
from datetime import date
from io import BytesIO
from itertools import pairwise
from pathlib import Path
from statistics import mean

from .inputs import instant, number
from .model import industry_at, physical

# Conservative publication bounds, not the forecast completion dates. December's
# archive and masthead differ by a day. Use the day after the later date.
EDITIONS = {
    "7d28012ff726ebeafd584905d842ded42bb3c9922550cb26e005af9cd4e27fb5": (
        "nov26",
        "November 2026",
        "2026-11-11T00:00:00Z",
        202610,
    ),
    "301dcb145c3eab85192ce824da4a31a0049ab3a97a6d5d0b7dff1b53a6e0dac0": (
        "dec26",
        "December 2026",
        "2026-12-09T00:00:00Z",
        202611,
    ),
}
SERIES = {
    "4atab": ("MGTCPUSX", "DFTCPUS", "MGTNIPUS", "DFNIPUS", "MGTSPUS", "DFPSPUS"),
    "4btab": ("MGROPUS", "DFROPUS", "ORCAPUS", "ORUTCUS"),
    "2tab": ("MGWHUUS_$", "DSWHUUS_$", "RACPUUS"),
}


def monthly_values(workbook, last):
    dates = list(workbook["Dates"].values)
    if dates[6][3] != last:
        raise ValueError("Historical cutoff mismatch")
    columns = [
        (i, m)
        for i, m in enumerate(dates[10])
        if isinstance(m, int) and 200001 <= m <= last and dates[12][i] == 1
    ]
    if not columns or columns[-1][1] != last:
        raise ValueError("No matching historical month")
    series = {}
    for sheet, names in SERIES.items():
        for row in workbook[sheet].values:
            if row[0] not in names:
                continue
            if row[0] in series:
                raise ValueError("Ambiguous STEO series")
            series[row[0]] = row
    result = {}
    for i, m in columns[-18:]:
        data = {code: number(series[code][i], code) for names in SERIES.values() for code in names}
        # 3:2:1 proxy using national wholesale prices and acquisition cost.
        price = 42 * (2 * data["MGWHUUS_$"] + data["DSWHUUS_$"]) / 3
        result[m] = dict(
            demand=data["MGTCPUSX"] + data["DFTCPUS"],
            supply=sum(data[k] for k in ("MGROPUS", "DFROPUS", "MGTNIPUS", "DFNIPUS")),
            stocks=data["MGTSPUS"] + data["DFPSPUS"],
            capacity=data["ORCAPUS"],
            utilization=data["ORUTCUS"],
            price=price,
            spread=price - data["RACPUUS"],
        )
    return result


def quarter_rows(months):
    keys = sorted(months)
    indices = [m // 100 * 12 + m % 100 for m in keys]
    if len(keys) != 18 or indices != list(range(indices[0], indices[0] + 18)):
        raise ValueError("Incomplete STEO time axis")
    result = []
    for offset in (0, 3, 12, 15):
        dates = keys[offset : offset + 3]
        end = dates[-1]
        row = {k: mean(months[d][k] for d in dates) for k in months[end]}
        row["unit"] = "million_bbl_per_day,million_bbl,USD_per_bbl"
        row["end"] = date(
            end // 100, end % 100, calendar.monthrange(end // 100, end % 100)[1]
        ).isoformat()
        result.append(row)
    return result


def extract(path, available_at):
    # The optional workbook reader is unnecessary for normal ranking/replay.
    raw = Path(path).read_bytes()
    checksum = hashlib.sha256(raw).hexdigest()
    if checksum not in EDITIONS:
        raise ValueError("Unreviewed EIA edition or changed bytes")
    from openpyxl import load_workbook

    slug, label, published, last = EDITIONS[checksum]
    if instant(available_at) < instant(published):
        raise ValueError("Receipt predates the publication bound")
    book = load_workbook(BytesIO(raw), read_only=True, data_only=True)
    try:
        if book["Dates"]["D1"].value != label:
            raise ValueError("Wrong STEO issue")
        months = monthly_values(book, last)
    finally:
        book.close()
    quarters = quarter_rows(months)
    doc = dict(
        subject="US_REFINING",
        period=quarters[-1]["end"],
        published_at=published,
        available_at=available_at,
        source=f"https://www.eia.gov/outlooks/steo/archives/{slug}_base.xlsx",
        revision=0,
        sha256=checksum,
        license="public_domain",
        data={"quarters": quarters},
    )
    return doc, months


def pilot(archives):
    vintages = []
    for path, received in archives:
        doc, months = extract(path, received)
        vintages.append((doc, months))
    vintages.sort(key=lambda pair: pair[0]["period"])
    if len({doc["period"] for doc, _ in vintages}) != len(vintages):
        raise ValueError("Duplicate STEO edition")
    revisions = []
    for (_, old), (_, new) in pairwise(vintages):
        common = max(old.keys() & new.keys())
        revisions.append(
            dict(
                month=common,
                earlier=old[common],
                later=new[common],
                change={k: new[common][k] - v for k, v in old[common].items()},
            )
        )
    panel = {"physical": {"US_REFINING": [doc for doc, _ in vintages]}, "capital": {}}
    cutoff = max(instant(doc["available_at"]) for doc, _ in vintages)
    state, receipts = industry_at(panel, "US_REFINING", cutoff, "research")
    if state["phase"] != "insufficient":
        raise ValueError("A physical-only release must not establish a cycle")
    return dict(
        id="IL-R003",
        industry="US_REFINING",
        provider="U.S. Energy Information Administration",
        series=SERIES,
        physical=panel["physical"],
        receipts=receipts,
        diagnostics=[physical(doc["data"]) for doc, _ in vintages],
        revisions=revisions,
        phase=state["phase"],
        reason=state["reason"],
        status="abstain",
        missing=[
            "sector_capex",
            "projects_and_closures",
            "marginal_cost",
            "forward_curve",
            "normal_spread",
            "global_universe",
            "company_and_market_panel",
        ],
        first_signal_at=None,
        positions=None,
        return_pct=None,
    )
