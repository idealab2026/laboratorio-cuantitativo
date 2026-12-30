"""Read-only, bounded daily inputs. Vendor responses never go to Pages."""

from __future__ import annotations

import hashlib
import json
import re
import time
from datetime import UTC, datetime, timedelta
from io import BytesIO
from urllib.request import Request, urlopen

from .inputs import digest, positive, session, stamp
from .international import FX, STEOPATH
from .sample import factors, parse_market
from .steo import monthly_values, quarter_rows


def clock():
    return datetime.now(UTC).replace(microsecond=0)


def get(url, market=False):
    headers = {"User-Agent": "MIDAS-verified-market-reader/1.0"} if market else {}
    with urlopen(Request(url, headers=headers), timeout=18) as response:
        if response.status != 200 or response.geturl() != url:
            raise ValueError("Unexpected provider response")
        raw = response.read(3_000_001)
    if not raw or len(raw) > 3_000_000:
        raise ValueError("Unexpected response size")
    return raw


def chart(symbol):
    time.sleep(0.45)
    url = (
        "https://query1.finance.yahoo.com/v8/finance/chart/"
        + symbol
        + "?interval=1d&range=2y&events=div%2Csplits"
    )
    raw = get(url, True)
    return url, raw, clock()


def quote(item, bar, rates, fx_prices):
    url, raw, received = bar
    ccy = item["currency"]
    d, _, closed = session(item["mic"], received, 2, 0)
    rows = parse_market(raw, item["ticker"], ccy, d)
    info = json.loads(raw)["chart"]["result"][0]["meta"]
    if info["exchangeName"] != {"XTKS": "JPX", "XNYS": "NYQ", "XASX": "ASX"}[item["mic"]]:
        raise ValueError("Wrong venue")
    positive(rows[d]["volume"], "volume")
    values = factors(rows, d, ccy, rates)
    receipt = {"chart": hashlib.sha256(raw).hexdigest()}
    fx, fx_at = 1, closed
    if ccy != "USD":
        fx, fx_at, receipt["fx"] = fx_prices[ccy]
        if not closed - timedelta(minutes=15) <= fx_at <= received:
            raise ValueError("No current FX quote")
    # Verified statement adapters must explicitly use this same split basis.
    values.update(
        currency=ccy, fx=fx, fx_at=stamp(fx_at), share_basis="local_split_adjusted_" + str(d)
    )
    return dict(
        subject=item["id"],
        published_at=stamp(closed),
        available_at=stamp(received),
        period=str(d),
        data=values,
        source=url,
        sha256=digest(receipt),
        license="internal_research",
        revision=0,
    )


def energy(prior):
    """Only original historical columns. Preserve local first receipt across reruns."""
    from openpyxl import load_workbook

    html = get("https://www.eia.gov/outlooks/steo/outlook.php").decode("utf-8", errors="replace")
    matches = re.findall(r'href="archives/([a-z]{3}\d{2})_base.xlsx"', html)
    slug = max(matches, key=lambda s: datetime.strptime(s, "%b%y"))
    url = STEOPATH + slug + "_base.xlsx"
    raw = get(url)
    sha = hashlib.sha256(raw).hexdigest()
    if prior and prior["sha256"] == sha:
        return prior
    now = clock()
    issue = datetime.strptime(slug, "%b%y").date()
    if issue > now.date():
        raise ValueError("Future issue")
    last = issue - timedelta(days=1)
    if prior and prior["period"] >= str(last):
        raise ValueError("Changed or old edition requires review")
    book = load_workbook(BytesIO(raw), data_only=True, read_only=True)
    try:
        if book["Dates"]["D1"].value != issue.strftime("%B %Y"):
            raise ValueError("Issue mismatch")
        quarters = quarter_rows(monthly_values(book, last.year * 100 + last.month))
    finally:
        book.close()
    # Actual receipt is a conservative publication bound, never backdated.
    return dict(
        subject="US_REFINING",
        period=str(last),
        published_at=stamp(now),
        available_at=stamp(now),
        revision=0,
        source=url,
        sha256=sha,
        license="public_domain",
        data={"quarters": quarters},
    )


def collect(securities, prior):
    if not securities:
        raise ValueError("No covered securities")
    issues, quotes, rates, fx_prices = {}, {}, {}, {}
    for ccy, symbol in FX.items():
        try:
            url, raw, when = chart(symbol)
            rates[ccy] = parse_market(raw, symbol, "JPY" if ccy == "JPY" else "USD", when.date())
            meta = json.loads(raw)["chart"]["result"][0]["meta"]
            fx = positive(meta["regularMarketPrice"], "current_fx")
            at = datetime.fromtimestamp(meta["regularMarketTime"], UTC)
            fx_prices[ccy] = (1 / fx if ccy == "JPY" else fx, at, hashlib.sha256(raw).hexdigest())
        except (OSError, ValueError, TypeError, KeyError, IndexError) as err:
            issues[ccy] = type(err).__name__
    for key, item in securities.items():
        try:
            quotes[key] = [quote(item, chart(item["ticker"]), rates, fx_prices)]
        except (OSError, ValueError, TypeError, KeyError, IndexError) as err:
            issues[key] = type(err).__name__
    try:
        flow = energy(prior)
    except (OSError, ValueError, TypeError, KeyError, IndexError) as err:
        issues["EIA"] = type(err).__name__
        flow = prior
    return quotes, flow, issues
