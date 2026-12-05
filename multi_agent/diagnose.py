#!/usr/bin/env python3
"""Research-only vote ablation; no orders, performance claims or state writes."""
from __future__ import annotations

import json
import math
from datetime import datetime
from pathlib import Path

from multi_agent.run import LOOKBACK, MAX_POSITIONS, SNAPSHOT_DIR, _schedule, _stdev, _returns, committee, validate
from market_data.revisions import load_effective


def diagnose(frames, decision):
    """Replay a recorded decision with information available by issuance.

    This is an explanatory counterfactual, not a backtest or a replacement
    decision. The original paper journal does not bind every lookback view, so
    reproducing its output alone is not proof of all original input bytes.
    """
    if len(frames) != LOOKBACK:
        raise ValueError("Exactly six closes required")
    issued = datetime.fromisoformat(decision["issued_at_utc"].replace("Z", "+00:00"))
    if issued.tzinfo is None:
        raise ValueError("Aware decision timestamp required")
    days = [d for d, _ in frames]
    if days != sorted(set(days)) or days[-1] != decision["session"]:
        raise ValueError("Wrong decision frame dates")
    expected = [i.date().isoformat() for i in _schedule(days[0], days[-1]).index]
    if days != expected:
        raise ValueError("Decision frames must cover consecutive XNYS sessions")
    for day, source in frames:
        available = datetime.fromisoformat(source["last_captured_at_utc"].replace("Z", "+00:00"))
        if source["base"]["session"] != day or available.tzinfo is None or available > issued:
            raise ValueError("Source not available at decision time")
    if frames[-1][1]["effective_sha256"] != decision["source_sha256"]:
        raise ValueError("Decision close source identity differs")
    sealed = decision.get("source_views")
    if sealed is not None:
        actual = [{"session": day, "effective_sha256": src["effective_sha256"],
                   "view_sha256": src["view_sha256"],
                   "available_at_utc": src["last_captured_at_utc"]} for day, src in frames]
        if sealed != actual:
            raise ValueError("Decision lookback view evidence differs")
    base = committee(frames)
    if base["targets"] != decision["targets"] or base["reason"] != decision["reason"]:
        raise ValueError("Replay does not match recorded decision")
    benchmark = [source["bars"]["SPY"]["close"] for _, source in frames]
    market_return = benchmark[-1] / benchmark[0] - 1
    common = set.intersection(*(set(src["bars"]) for _,src in frames)) - {"SPY"}
    variants = {x: [] for x in ("current", "without_technical", "without_relative", "without_risk", "without_market_veto")}
    for ticker in sorted(common):
        rows = [src["bars"][ticker] for _,src in frames]
        prices = [row["close"] for row in rows]
        if not all(type(p) in (float,int) and math.isfinite(p) and p > 0 for p in prices):
            continue
        if prices[-1] < 5 or rows[-1]["volume"] < 100000:
            continue
        momentum = prices[-1]/prices[0]-1
        relative = momentum-market_return
        vol = _stdev(_returns(prices))
        checks = {"technical":momentum > .01, "relative":relative > .005,
                  "risk":vol <= .045, "positive":momentum >= 0, "market":market_return > 0}
        score = .5*momentum+.4*relative-.5*vol
        for name in variants:
            required = ["technical", "relative", "risk", "positive", "market"]
            omitted = {"without_technical":"technical", "without_relative":"relative",
                       "without_risk":"risk", "without_market_veto":"market"}.get(name)
            if all(checks[c] for c in required if c != omitted):
                variants[name].append((score,ticker))
    targets = {name:[t for _,t in sorted(rows,key=lambda x:(-x[0],x[1]))[:MAX_POSITIONS]]
               for name,rows in variants.items()}
    if targets["current"] != base["targets"]:
        raise ValueError("Ablation does not reproduce production logic")
    return {"schema":"midas.debate_ablation_research.v1", "decision_session":decision["session"],
            "issued_at_utc":decision["issued_at_utc"], "frames":[{"session":d,
            "effective_sha256":s["effective_sha256"],"view_sha256":s["view_sha256"],
            "available_at_utc":s["last_captured_at_utc"]} for d,s in frames],
            "benchmark_return_5":base.get("benchmark_return_5"),"recorded_targets":decision["targets"],
            "variant_candidate_counts":{k:len(v) for k,v in variants.items()},
            "variant_targets":targets, "trading_signal":None, "performance":None,
            "limitations":["Exploratory counterfactual, not an observed decision or execution.",
            "No out-of-sample, benchmark performance, transaction cost or economic value estimate.",
            "Lookback view hashes were not individually committed in the original decision." if sealed is None else
            "View hashes are recorded; a matching replay does not establish predictive value."]}


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger",type=Path,default=Path("multi_agent_state/ledger.json"))
    args=parser.parse_args()
    ledger=json.loads(args.ledger.read_text(encoding="utf8"));validate(ledger)
    if not ledger["decisions"]:
        raise ValueError("No recorded decision to investigate")
    decision=ledger["decisions"][-1]
    day=datetime.fromisoformat(decision["session"]).date()
    from datetime import timedelta
    sessions=[i.date().isoformat() for i in _schedule(day-timedelta(days=30),day).index[-LOOKBACK:]]
    frames=[(day,load_effective(SNAPSHOT_DIR,day)) for day in sessions]
    print(json.dumps(diagnose(frames,decision),ensure_ascii=False,indent=2,sort_keys=True))

if __name__ == "__main__":
    main()
