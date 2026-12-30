"""Prespecified diagnostic of international components. Never feeds forward returns."""

from __future__ import annotations

import calendar
import csv
import hashlib
import json
import math
import re
import sys
import zipfile
from datetime import UTC, datetime, timedelta
from pathlib import Path
from statistics import mean, stdev

from .inputs import decision_clock, positive, session, stamp
from .model import industry_at, physical
from .steo import monthly_values, quarter_rows

REGIONS = ("North_America", "Europe", "Japan", "Asia_Pacific_ex_Japan")
TICKERS = {
    "XNYS": ("PBF", "DINO", "DK", "PARR", "CVI"),
    "XTKS": ("5021.T", "5019.T", "5020.T"),
    "XASX": ("ALD.AX", "VEA.AX"),
}
FX = {"JPY": "JPY=X", "AUD": "AUDUSD=X"}
BASE = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
STEOPATH = "https://www.eia.gov/outlooks/steo/archives/"


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def series(path, names):
    with zipfile.ZipFile(path) as book:
        (item,) = book.infolist()
        if item.file_size > 5_000_000:
            raise ValueError("Oversized source")
        lines = book.read(item).decode("latin1").splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(","))
    if len(names) == 2 and "Value Weighted Returns -- Monthly" not in lines[start - 1]:
        raise ValueError("Unexpected weighting")
    labels = [x.strip() for x in lines[start].split(",")]
    cols = [labels.index(k) for k in names]
    rows = {}
    for fields in csv.reader(lines[start + 1 :]):
        if not fields or not re.fullmatch(r"\d{6}", fields[0].strip()):
            break
        month = int(fields[0])
        if month in rows:
            raise ValueError("Repeated month")
        vals = [float(fields[i]) for i in cols]
        if all(math.isfinite(x) and x > -99.99 for x in vals):
            rows[month] = [x / 100 for x in vals]
    return rows


def metrics(seq):
    wealth = peak = 1.0
    dd = 0.0
    for r in seq:
        wealth *= positive(1 + r, "wealth multiplier")
        peak = max(peak, wealth)
        dd = min(dd, wealth / peak - 1)
    return dict(
        cagr_pct=100 * (wealth ** (12 / len(seq)) - 1),
        max_drawdown_pct=100 * dd,
        volatility_pct=100 * math.sqrt(12) * stdev(seq),
    )


def difference(deltas, lag):
    """Annualised arithmetic paired spread and Bartlett HAC interval in points."""
    n = len(deltas)
    if n <= lag:
        raise ValueError("Insufficient independent dates")
    mu = mean(deltas)
    centered = [x - mu for x in deltas]
    variance = sum(x * x for x in centered)
    for k in range(1, lag + 1):
        cov = sum(a * b for a, b in zip(centered[k:], centered))
        variance += 2 * (1 - k / (lag + 1)) * cov
    se = math.sqrt(max(0, variance)) / n
    return dict(
        annualized_pp=1200 * mu,
        nw_lags=lag,
        ci95_pp=[1200 * (mu - 1.96 * se), 1200 * (mu + 1.96 * se)],
    )


def style_test(folder):
    panel = {}
    for area in REGIONS:
        a = series(
            folder / f"{area}_32_Portfolios_ME_BE-ME_INV(TA)_2x4x4_CSV.zip",
            ["ME1 BM4 LoINV", "SMALL HiBM HiINV"],
        )
        b = series(folder / f"{area}_3_Factors_CSV.zip", ["Mkt-RF", "RF", "SMB"])
        panel[area] = {m: a[m] + [b[m][0] + b[m][1]] for m in a.keys() & b.keys()}
    months = [y * 100 + m for y in range(1991, 2026) for m in range(1, 13)]
    usable = [m for m in months if all(m in p for p in panel.values())]
    panel["equal_regions"] = {
        m: [mean(c) for c in zip(*(p[m] for p in panel.values()))] for m in usable
    }
    result = {"missing": sorted(set(months) - set(usable))}
    for label, lo, hi in (("design", 1991, 2010), ("holdout", 2011, 2025)):
        rows = result[label] = {}
        window = [m for m in usable if lo <= m // 100 <= hi]
        for area, obs in panel.items():
            low, high, market = map(list, zip(*(obs[m] for m in window)))
            years = {}
            for y in range(lo, hi + 1):
                block = [obs[m] for m in window if m // 100 == y]
                if len(block) == 12:
                    years[y] = [100 * (math.prod(1 + x for x in r) - 1) for r in zip(*block)]
            rows[area] = dict(
                months=len(window),
                low=metrics(low),
                high=metrics(high),
                market=metrics(market),
                years=years,
                winning_years=sum(a > b for a, b, _ in years.values()),
                vs_high=difference([x - y for x, y in zip(low, high)], 12),
                vs_market=difference([x - y for x, y in zip(low, market)], 12),
                stress_cagr_pct=metrics([(1 + x) * 0.995 ** (1 / 12) - 1 for x in low])["cagr_pct"],
            )
    return result


def refining(folder):
    from openpyxl import load_workbook

    text = (folder / "steo.html").read_text()
    pairs = re.findall(
        r'<td>\s*(\d{1,2}/\d{1,2}/202[2-6])\s*</td>\s*<td>.*?</td>\s*<td>.*?href="archives/([a-z]{3}2[2-6])_base.xlsx"',
        text,
    )
    if len(set(slug for _, slug in pairs)) != 60 or len(pairs) != 60:
        raise ValueError("Incomplete STEO archive")
    rows, previous = [], {}
    for release, slug in reversed(pairs):
        path = folder / (slug + "_base.xlsx")
        issued = datetime.strptime(release, "%m/%d/%Y").date()
        if slug != issued.strftime("%b%y").lower():
            raise ValueError("Wrong release date")
        last = issued.replace(day=1) - timedelta(days=1)
        book = load_workbook(path, data_only=True, read_only=True)
        record = {"issue": slug, "archived_release": str(issued), "sha256": checksum(path)}
        try:
            if book["Dates"]["D1"].value != issued.strftime("%B %Y"):
                raise ValueError("Wrong workbook")
            try:
                months = monthly_values(book, last.year * 100 + last.month)
            except KeyError as error:
                if error.args[0] not in ("MGTNIPUS", "MGWHUUS_$", "DSWHUUS_$"):
                    raise
                record["incompatible"] = str(error)
                previous = {}
                rows.append(record)
                continue
        finally:
            book.close()
        if previous:
            common = max(previous.keys() & months.keys())
            record["revision_mmbbl"] = months[common]["stocks"] - previous[common]["stocks"]
        previous = months
        # Simulated historical availability only. A conservative two-day buffer
        # after the archived date is never used in the forward journal.
        bound = str(issued + timedelta(days=2)) + "T00:00:00Z"
        flow = dict(
            subject="US_REFINING",
            period=str(last),
            published_at=bound,
            available_at=bound,
            license="public_domain",
            source=STEOPATH + path.name,
            revision=0,
            sha256=record["sha256"],
            data={"quarters": quarter_rows(months)},
        )
        when = datetime(
            issued.year,
            issued.month,
            calendar.monthrange(issued.year, issued.month)[1],
            23,
            tzinfo=UTC,
        )
        cutoff, final = decision_clock(str(session("XNYS", when, 2, 0)[0]))
        if not final:
            raise ValueError("Wrong month end")
        panel = {"physical": {"US_REFINING": [flow]}, "capital": {}}
        state, proof = industry_at(panel, "US_REFINING", cutoff, "research")
        if not proof or state["phase"] != "insufficient":
            raise ValueError("Invalid availability or unsupported decision")
        record.update(
            cutoff=stamp(cutoff), phase=state["phase"], changes=physical(flow["data"])["latest"]
        )
        rows.append(record)
    diffs = [r["revision_mmbbl"] for r in rows if "revision_mmbbl" in r]
    return dict(
        editions=len(rows),
        eligible=sum("phase" in r for r in rows),
        abstentions=sum(r.get("phase") == "insufficient" for r in rows),
        overlapping_pairs=len(diffs),
        changed=sum(abs(x) > 1e-8 for x in diffs),
        mean_absolute_revision_mmbbl=mean(map(abs, diffs)),
        rows=rows,
    )


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    print(
        json.dumps(
            {"style": style_test(folder), "refining": refining(folder)}, allow_nan=False, indent=2
        )
    )
