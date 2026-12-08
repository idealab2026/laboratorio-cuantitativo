#!/usr/bin/env python3
"""Reproduce the GLP-1 market comparison, not the HIMS equity valuation.

Run: python3 research/hims/2026-12-08/tweet_calculations.py
The sibling JSON contains the dated primary-source observations and assumptions.
No external packages required. A passing result validates arithmetic only.
"""
import json
from decimal import Decimal
from pathlib import Path

D = Decimal
p = Path(__file__).with_suffix(".json")
data = json.loads(p.read_text(encoding="utf-8"), parse_float=D)
i = data["inputs"]
thousand = D(1000)
lilly = {k: D(v["nine_months"] + v["q3"]) / thousand
         for k, v in i["lilly"].items()}

def case(mode):
    novo = {k: D(v["nine_months_" + mode] + v["q3"]) / i["dkk_per_usd"] / thousand
            for k, v in i["novo"].items()}
    tir = lilly["Mounjaro"] + lilly["Zepbound"]
    sem = sum(novo[k] for k in ("Wegovy_injection", "Wegovy_pill", "Ozempic", "Rybelsus"))
    lir = novo["Saxenda"] + novo["Victoza"]
    dul = lilly["Trulicity"]
    total = tir + sem + dul + lir
    return {"by_drug": novo, "tirzepatide": tir, "semaglutide": sem,
            "dulaglutide": dul, "liraglutide": lir, "aggregate": total,
            "ratio_to_netflix": total / i["netflix_fy_guidance"]}

results = {"lilly_by_drug": lilly, "adjusted": case("adjusted"),
           "reported": case("reported"),
           "apple_usd_bn": {k: D(v) / thousand for k, v in i["apple"].items()},
           "netflix_usd_bn": i["netflix_fy_guidance"]}

def verify(actual, expected, label="outputs"):
    if isinstance(actual, dict):
        if set(actual) != set(expected):
            raise ValueError(f"{label}: different keys")
        for key in actual:
            verify(actual[key], expected[key], f"{label}.{key}")
    elif abs(D(actual) - D(expected)) > D("0.000000000051"):
        raise ValueError(f"{label}: {actual} != {expected}")

verify(results, data["outputs"])
print(json.dumps(results, default=str, ensure_ascii=False, indent=2))
print("Arithmetic reconciliation passed; scope, assumptions and sources require independent review.")
