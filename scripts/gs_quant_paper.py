#!/usr/bin/env python3
"""Independent GS Quant-inspired research cohort, NOT Goldman Sachs strategies.
Daily decisions from verified common snapshots; next-open OHLC paper convention
recorded after the session, not a contemporaneous execution or broker fill.
No API credentials, no real-money orders, no backfilled signals.
"""
from __future__ import annotations
import copy
import json
import math
import os
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from market_data import mktx, cash_rights
from market_data.revisions import load_effective, unavailable_symbols
from tfg_ahp.data import load_universe, eligible_session
from operational_clock import _write

STATE = ROOT / "data/gs-quant-paper.json"
START = "2026-11-25"
# From the incident onward, a close-time source cannot prove an opening fill.
OBSERVED_OPEN_REQUIRED_FROM = "2026-12-04"
CAPITAL = 100000.
FEE = .001
SLIP = .0005
BORROW = .03
LOOKBACK = 21
MIN_COVERAGE = 350
NAMES = {
    "GS-01": "Momentum ajustado por volatilidad",
    "GS-02": "Reversión a la media (z-score)",
    "GS-03": "Risk parity (ERC)",
    "GS-04": "Pairs trading (OLS long/short)",
    "GS-05": "Multifactor cuantitativo",
    "GS-SPY": "Referencia SPY"
}
PAIRS = (("KO","PEP"),("V","MA"),("XOM","CVX"),("HD","LOW"),("JPM","BAC"),("PG","CL"))
RISK_SET = ("AAPL","MSFT","JPM","JNJ","PG","XOM","COST","UNH","NEE","CAT","WMT","DUK")

def blank():
    return {"schema":"midas.gs_quant_research.v1","campaign_start":START,
            "currency":"USD","initial_capital":CAPITAL,
            "execution_policy":"prospective_next_open_ohlc_simulation_after_close",
            "commission":FEE,"slippage":SLIP,"annual_short_borrow_assumption":BORROW,
            "books":{k:{"name":name,"cash":CAPITAL,"positions":{},"pending":None,
                       "last_session":None,"history":[],"trades":[],"signals":[],
                       "status":"awaiting_first_signal","diagnostic":None}
                     for k,name in NAMES.items()}}

def sha(value):
    import hashlib
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),
                         allow_nan=False).encode()).hexdigest()

def dates_for(session):
    import pandas_market_calendars as calendars
    day=date.fromisoformat(session)
    sch=calendars.get_calendar("XNYS").schedule(
        start_date=day-timedelta(days=60),end_date=day+timedelta(days=12))
    days=[d.date().isoformat() for d in sch.index]
    i=days.index(session)
    if i<LOOKBACK-1 or i==len(days)-1:
        raise ValueError("Insufficient exchange calendar")
    return days[i-LOOKBACK+1:i+1], days[i-1], days[i+1], sch.loc[days[i+1],"market_open"].to_pydatetime()

def panel_from_snapshots(snapshots, symbols):
    # Exact consecutive sessions only. No filling missing bars, no price
    # normalization across a split or ticker transition. Price signals only;
    # cash distributions enter the ledger separately.
    result={}
    for t in sorted(symbols):
        rows=[s["bars"].get(t) for s in snapshots]
        if any(r is None or r.get("split") for r in rows):
            continue
        if len({r["provider_symbol"] for r in rows})!=1:
            continue
        p=np.array([r["close"] for r in rows],dtype=float)
        if len(p)==LOOKBACK and np.isfinite(p).all() and (p>0).all():
            result[t]=p
    return result

def equal_top(scores, n=10, fraction=.90):
    return {t:fraction/n for t,score in sorted(scores.items(),key=lambda r:(-r[1],r[0]))[:n]}

def risk_parity(returns):
    """Long-only equal risk contribution, diagonal shrinkage for stability."""
    cov=np.cov(returns,rowvar=False,ddof=1)
    cov=.8*cov+.2*np.diag(np.diag(cov))+np.eye(cov.shape[0])*1e-10
    x=np.ones(cov.shape[0])/np.sqrt(np.diag(cov))
    for _ in range(1000):
        old=x.copy()
        for i in range(len(x)):
            a=cov[i,i]; b=cov[i]@x-a*x[i]
            x[i]=2/(math.sqrt(b*b+4*a)+b)
        if np.max(np.abs(x-old)/(1+np.abs(old)))<1e-10:
            break
    else:
        raise ValueError("Risk parity did not converge")
    return x/x.sum()

def targets_for(slot,panel):
    if slot=="GS-SPY":
        if "SPY" not in panel: raise ValueError("Missing benchmark history")
        return {"SPY":.90}
    if len(set(panel)-{"SPY"})<MIN_COVERAGE:
        raise ValueError("Insufficient complete price history")
    ret={t:np.diff(np.log(p)) for t,p in panel.items() if t!="SPY"}
    vol={t:float(np.std(r,ddof=1)) for t,r in ret.items()}
    mom={t:float(np.log(panel[t][-1]/panel[t][0])) for t in ret}
    if slot=="GS-01":
        return equal_top({t:mom[t]/vol[t] for t in ret if vol[t]>1e-8 and mom[t]>0})
    if slot=="GS-02":
        scores={}
        for t in ret:
            p=np.log(panel[t]); s=float(np.std(p[:-1],ddof=1))
            if s>1e-8:
                z=float((p[-1]-p[:-1].mean())/s)
                if z < -1.5: scores[t]=-z
        return equal_top(scores)
    if slot=="GS-03":
        names=[t for t in RISK_SET if t in ret and vol[t]>1e-8]
        if len(names)<8: raise ValueError("Insufficient risk-parity basket")
        w=risk_parity(np.column_stack([ret[t] for t in names]))
        return {t:float(.90*v) for t,v in zip(names,w)}
    if slot=="GS-04":
        ranked=[]
        for a,b in PAIRS:
            if a not in ret or b not in ret: continue
            x=np.log(panel[b]); y=np.log(panel[a])
            if np.std(x[:-1])<1e-8: continue
            beta,alpha=np.polyfit(x[:-1],y[:-1],1)
            resid=y[:-1]-alpha-beta*x[:-1]
            std=float(np.std(resid,ddof=1))
            corr=float(np.corrcoef(ret[a][:-1],ret[b][:-1])[0,1])
            if std<=1e-8 or not math.isfinite(corr) or corr<.4 or not .2<=beta<=3: continue
            z=float((y[-1]-alpha-beta*x[-1]-resid.mean())/std)
            if abs(z)>=1.5: ranked.append((abs(z),a,b,z))
        out={}
        for _,a,b,z in sorted(ranked,key=lambda x:(-x[0],x[1],x[2]))[:5]:
            # Dollar-neutral legs; beta is signal estimation, not hedge sizing.
            out[a]=-.09 if z>0 else .09
            out[b]=-out[a]
        return out
    if slot=="GS-05":
        def ranks(values):
            order=sorted(values,key=lambda t:(values[t],t))
            return {t:i/max(1,len(order)-1) for i,t in enumerate(order)}
        r1=ranks(mom); r2=ranks({t:-vol[t] for t in ret})
        r3=ranks({t:-float(np.sum(ret[t][-5:])) for t in ret})
        return equal_top({t:.5*r1[t]+.3*r2[t]+.2*r3[t] for t in ret})
    raise ValueError("Unknown strategy")

def validate_targets(slot,weights,universe):
    if not isinstance(weights,dict) or set(weights)-set(universe):
        raise ValueError("Foreign target")
    if any(type(w) not in (float,int) or not math.isfinite(w) or abs(w)>.90 for w in weights.values()):
        raise ValueError("Invalid target")
    gross=sum(abs(w) for w in weights.values())
    if gross>.90000001 or (slot!="GS-04" and any(w<0 for w in weights.values())):
        raise ValueError("Exposure violation")
    if slot=="GS-04" and abs(sum(weights.values()))>1e-8:
        raise ValueError("Pairs not dollar neutral")
    if slot=="GS-SPY" and set(weights)!={"SPY"}:
        raise ValueError("Invalid benchmark")

def validate(state):
    seed=blank()
    for k in ("schema","campaign_start","currency","initial_capital","execution_policy",
              "commission","slippage","annual_short_borrow_assumption"):
        if state.get(k)!=seed[k]: raise ValueError("Changed campaign contract")
    if set(state["books"])!=set(NAMES): raise ValueError("Changed cohort")
    for slot,b in state["books"].items():
        if b["name"]!=NAMES[slot] or not math.isfinite(b["cash"]) or b["cash"]<0:
            raise ValueError("Invalid cash or identity")
        if any(not math.isfinite(v) or v==0 or (v<0 and slot!="GS-04") for v in b["positions"].values()):
            raise ValueError("Invalid position")
        h=b["history"]
        cash_rights.value(b, b["last_session"])
        if b.get("receivables") or b.get("events"):
            if set(b.get("receivables", {})) - {mktx.ACTION}:
                raise ValueError("Unreviewed GS receivable")
            mktx.verified_amount(slot, b, b["last_session"])
        if h:
            if b["last_session"]!=h[-1]["date"] or any(x["date"]<START or not math.isfinite(x["nav"]) or x["nav"]<=0 for x in h):
                raise ValueError("Invalid dated NAV")
            if any(a["date"]>=z["date"] for a,z in zip(h,h[1:])):
                raise ValueError("Nonmonotone NAV")
        elif b["last_session"] is not None or b["positions"] or b["trades"]:
            raise ValueError("Economics without ledger")
        if b["pending"] and b["pending"]["signal_session"]!=b["last_session"]:
            raise ValueError("Pending decision does not match last session")
    return True


def execution_scope(slot, positions, weights, session, previous=None):
    """Apply listing eligibility to a sealed instruction, never redistribute."""
    suspended = (set(positions) | set(weights)) & unavailable_symbols(session)
    excluded = set(suspended)
    if slot == "GS-04":
        # A pair is a single trade idea. Never initiate one naked leg.
        for pair in PAIRS:
            if suspended.intersection(pair):
                excluded.update(set(pair) & set(weights))
    targets = {t: w for t, w in weights.items() if t not in excluded}
    validate_targets(slot, targets, set(weights))
    required = (set(positions) - suspended) | set(targets)
    scope = {}
    if suspended:
        claims = {}
        for ticker in sorted(suspended & set(positions)):
            claims[ticker] = (mktx.opening_value(slot, positions[ticker], session) if ticker == "MKTX"
                              else cash_rights.opening_value(ticker, positions[ticker], session, previous))
        scope = {"suspended_symbols": sorted(suspended), "reserved_claims": claims,
                 "excluded_targets": sorted(excluded & set(weights))}
    return required, targets, scope


def _opening_context(book, session, slot=None):
    """Use pre-open holdings for ex-date economics after an observed rebalance."""
    marker = book.get("forward_executions", {}).get(session)
    if marker is None:
        return book["positions"], None
    prior = marker.get("prior_close_positions")
    hexadecimal = lambda value, n: (isinstance(value,str) and len(value)==n
                                    and all(c in "0123456789abcdef" for c in value))
    if (marker.get("execution") != "forward_observed_paper" or book.get("pending") is not None
            or not isinstance(prior, dict)
            or any(not isinstance(t,str) or type(q) not in (int,float) or not math.isfinite(q) or not q
                   for t,q in prior.items())
            or not hexadecimal(marker.get("lock_sha256"),64)
            or not hexadecimal(marker.get("source_commit"),40)
            or not hexadecimal(marker.get("signal_sha256"),64)
            or not book.get("signals") or book["signals"][-1].get("sha256") != marker["signal_sha256"]
            or type(marker.get("fills_count")) is not int or marker["fills_count"] < 0
            or type(marker.get("target_count")) is not int or marker["target_count"] < 0
            or type(marker.get("fees")) not in (int,float) or not math.isfinite(marker["fees"]) or marker["fees"] < 0):
        raise ValueError("Invalid observed GS opening evidence")
    fills=[x for x in book["trades"] if x.get("date")==session
           and x.get("lock_sha256")==marker["lock_sha256"]]
    if (len(fills)!=marker["fills_count"] or any(
            f.get("execution")!="forward_observed_paper" or f.get("signal_sha256")!=marker["signal_sha256"]
            or f.get("source_commit")!=marker["source_commit"] for f in fills)):
        raise ValueError("Observed GS fills do not match opening evidence")
    try:
        prior_cash=float(marker["prior_cash"])
        weights=marker["target_weights"]
        references=marker["previous_closes"]
        observations=marker["quote_evidence"]
        required=set(prior)|set(weights)
        excluded = set()
        if slot and (marker.get("suspended_symbols") or
                     (set(prior) | set(book["signals"][-1]["weights"])) & unavailable_symbols(session)):
            signed = book["signals"][-1]
            required, expected, scope = execution_scope(slot, prior, signed["weights"], session, book["last_session"])
            if (not scope or weights != expected or marker["target_count"] != len(expected)
                    or signed["sha256"] != sha({k:v for k,v in signed.items() if k != "sha256"})
                    or any(marker.get(k) != v for k,v in scope.items())):
                raise ValueError("GS suspension mismatch")
            excluded = set(scope["suspended_symbols"])
        if (not math.isfinite(prior_cash) or prior_cash<0 or not isinstance(weights,dict)
                or set(references)!=required or set(observations)!=required
                or not hexadecimal(marker.get("source_view_sha256"),64)):
            raise ValueError
        _,_,target,opening=dates_for(book["last_session"])
        stamp=datetime.fromisoformat(marker["observed_at_utc"].replace("Z","+00:00"))
        if target!=session or not opening<=stamp<=opening+timedelta(minutes=30):
            raise ValueError
        from operational_clock import _quote_valid
        if any(not _quote_valid(observations[t],stamp,{"open":opening}) for t in required):
            raise ValueError
        if excluded:
            nav = (prior_cash + sum(q*observations[t]["price"] for t,q in prior.items() if t not in excluded)
                   + sum(map(float, scope["reserved_claims"].values()))
                   + mktx.verified_amount(slot, book, book["last_session"])
                   + cash_rights.value(book, book["last_session"]))
            if not math.isclose(nav, marker["opening_nav"], rel_tol=0, abs_tol=1e-7):
                raise ValueError("Invalid GS reserved value")
            for t in required:
                target = math.trunc(nav * weights.get(t,0.) / observations[t]["price"] * 1e6) / 1e6
                if not math.isclose(book["positions"].get(t,0.), target, rel_tol=0, abs_tol=1e-8):
                    raise ValueError("Invalid executable GS weight")
        reconstructed=dict(prior)
        for fill in fills:
            qty,price,fee=float(fill["shares"]),float(fill["price"]),float(fill["fee"])
            if not all(math.isfinite(x) for x in (qty,price,fee)) or not qty or price<=0 or fee<0:
                raise ValueError
            ticker=fill["ticker"]
            if ticker not in required:
                raise ValueError
            reconstructed[ticker]=reconstructed.get(ticker,0.)+qty
        reconstructed={t:q for t,q in reconstructed.items() if abs(q)>1e-9}
        expected_cash=prior_cash-sum(f["shares"]*f["price"]+f["fee"] for f in fills)
        if (set(reconstructed)!=set(book["positions"]) or
                any(not math.isclose(q,book["positions"][t],rel_tol=0,abs_tol=1e-8)
                    for t,q in reconstructed.items()) or
                not math.isclose(expected_cash,book["cash"],rel_tol=0,abs_tol=1e-7)):
            raise ValueError
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as exc:
        raise ValueError("Observed GS accounting or quote evidence is inconsistent") from exc
    return {t:q for t,q in prior.items() if t not in excluded}, marker


def _opening_result(marker):
    return {"status":"observed", "target_count":marker["target_count"],
            "fills":marker["fills_count"], "fees":marker["fees"],
            "signal_sha256":marker["signal_sha256"], "lock_sha256":marker["lock_sha256"],
            **{k:marker[k] for k in ("suspended_symbols","excluded_targets") if k in marker}}


def advance_book(slot,old,session,previous,next_session,now,source,history_hashes,panel,universe):
    b=copy.deepcopy(old)
    if b["last_session"]==session: return b
    if b["last_session"] and b["last_session"]!=previous:
        raise ValueError("Session gap: manual mark-only recovery required")
    if not b["last_session"] and session!=START:
        raise ValueError("Initial session missed; no retroactive launch")
    prior_positions, observed = _opening_context(b, session, slot)
    mktx.recognize(slot, b, session, now)
    cash_rights.recognize(b, session, previous)
    bars=source["bars"]; held=set(b["positions"])
    if (held | set(prior_positions)) & unavailable_symbols(session):
        raise ValueError("Suspended GS holding requires review")
    if any(t not in bars or bars[t].get("split") for t in held | set(prior_positions)):
        raise ValueError("Held quote or corporate action unavailable")
    if b["last_session"]:
        # Only the prior close holdings earn/pay ex-date cash distributions;
        # a short has a manufactured-dividend debit and assumed borrow charge.
        days=(date.fromisoformat(session)-date.fromisoformat(previous)).days
        b["cash"]+=sum(q*bars[t]["dividend"] for t,q in prior_positions.items())
        b["cash"]-=sum(-q*bars[t]["open"]*BORROW*days/365
                       for t,q in prior_positions.items() if q<0)
    p=b["pending"]
    # Preserve the outcome of today's frozen plan independently of the
    # next signal. A newly frozen signal does not prove yesterday's fill.
    execution=(_opening_result(observed) if observed else
               {"status":"no_pending_order","target_count":0,"fills":0})
    b["diagnostic"]=None
    if p:
        if p["target_session"]!=session:
            raise ValueError("Expired order: never execute retrospectively")
        # The frozen signal must be exactly the persisted decision, issued
        # before today's opening. A changed weight or timestamp is not tradable.
        if p.get("sha256")!=sha({k:v for k,v in p.items() if k!="sha256"}) or not b["signals"] or b["signals"][-1]!=p:
            raise ValueError("Pending signal provenance mismatch")
        _,_,expected_target,opening=dates_for(previous)
        issued=datetime.fromisoformat(p["issued_at_utc"].replace("Z","+00:00"))
        import pandas_market_calendars as calendars
        previous_close=calendars.get_calendar("XNYS").schedule(
            start_date=previous,end_date=previous).iloc[0]["market_close"].to_pydatetime()
        if (p["signal_session"]!=previous or expected_target!=session or
                issued.tzinfo is None or not previous_close<=issued<opening):
            raise ValueError("Pending signal was not frozen in its causal window")
        weights=p["weights"]; validate_targets(slot,weights,universe)
        required=held|set(weights)
        missing=sorted(t for t in required if t not in bars)
        splits=sorted(t for t in required if t in bars and bars[t].get("split"))
        execution.update(signal_sha256=p["sha256"],target_count=len(weights))
        suspended = sorted(required & unavailable_symbols(session))
        if suspended:
            # With no observed receipt, a halt alone cannot explain why the
            # rest did not trade. Record both facts without inventing fills.
            b["diagnostic"]="opening_rebalance_cancelled_no_observed_execution"
            execution.update(status="cancelled", reason="no_observed_open_execution",
                             suspended_symbols=suspended)
        elif session >= OBSERVED_OPEN_REQUIRED_FROM:
            # A daily bar proves a mark, not that an order was observed at the
            # open. Keep the existing position and freeze a fresh decision below.
            b["diagnostic"]="opening_rebalance_cancelled_no_observed_execution"
            execution.update(status="cancelled",reason="no_observed_open_execution")
        elif missing or splits:
            b["diagnostic"]="opening_rebalance_cancelled_missing_exact_bar_or_split"
            execution.update(status="cancelled",missing_symbols=missing,split_symbols=splits)
        else:
            open_nav=b["cash"]+sum(q*bars[t]["open"] for t,q in b["positions"].items())
            if open_nav<=0: raise ValueError("Nonpositive opening NAV")
            desired={t:math.trunc(open_nav*w/bars[t]["open"]*1e6)/1e6
                     for t,w in weights.items()}
            fills=[]
            for t in sorted(required):
                delta=desired.get(t,0)-b["positions"].get(t,0)
                if abs(delta)<1e-9: continue
                px=bars[t]["open"]*(1+SLIP if delta>0 else 1-SLIP)
                fee=abs(delta)*px*FEE
                b["cash"]-=delta*px+fee
                fills.append({"date":session,"ticker":t,"shares":delta,"price":px,
                              "fee":fee,"signal_sha256":p["sha256"],
                              "source_sha256":source["effective_sha256"],
                              "recorded_at_utc":now.isoformat(),
                              "execution":"next_open_ohlc_paper_not_observed"})
            if b["cash"]<0: raise ValueError("Cash constraint")
            b["positions"]={t:q for t,q in desired.items() if q}
            b["trades"].extend(fills)
            execution.update(status="simulated" if fills else "no_change",fills=len(fills),
                             fees=sum(f["fee"] for f in fills))
    nav=b["cash"]+sum(q*bars[t]["close"] for t,q in b["positions"].items())
    nav+=mktx.verified_amount(slot, b, session) + cash_rights.value(b, session)
    if not math.isfinite(nav) or nav<=0 or b["cash"]<0:
        raise ValueError("Invalid closing economics")
    b["history"].append({"date":session,"nav":nav,"source_sha256":source["effective_sha256"],
                         "opening_execution":execution})
    b["last_session"]=session
    b["pending"]=None
    try:
        blocked = unavailable_symbols(next_session)
        weights=targets_for(slot,{t:series for t,series in panel.items() if t not in blocked})
        if set(weights) & blocked:
            raise ValueError("Suspended security in GS selection")
        validate_targets(slot,weights,universe)
        signal={"signal_session":session,"target_session":next_session,
                "issued_at_utc":now.isoformat(),"weights":weights,
                "source_hashes":history_hashes}
        signal["sha256"]=sha(signal)
        b["signals"].append(signal)
        b["pending"]=signal
        b["status"]="paper_signal_frozen"
    except ValueError as exc:
        b["status"]="marked_no_new_signal"
        # Retain today's cancellation reason even if the new signal fails.
        b["diagnostic"]="; ".join(filter(None,[b["diagnostic"],str(exc)]))
    return b

def recover_missed_mark(slot, old, day, now, source):
    """Late NAV only; expire missed targets rather than simulate a late trade."""
    b=copy.deepcopy(old)
    _,previous,target,next_open=dates_for(day)
    if b["last_session"]!=previous or now<next_open:
        raise ValueError("Not an expired consecutive mark session")
    prior_positions, observed = _opening_context(b, day, slot)
    mktx.recognize(slot, b, day, now)
    cash_rights.recognize(b, day, previous)
    bars=source["bars"]
    if any(t not in bars or bars[t].get("split") for t in set(b["positions"]) | set(prior_positions)):
        raise ValueError("Missing held quote or split during missed mark")
    pending=b["pending"]
    if pending and (pending["target_session"]!=day
                    or pending["signal_session"]!=previous
                    or pending.get("sha256")!=sha({k:v for k,v in pending.items() if k!="sha256"})
                    or not b["signals"] or b["signals"][-1]!=pending):
        raise ValueError("Expired decision provenance mismatch")
    days=(date.fromisoformat(day)-date.fromisoformat(previous)).days
    b["cash"]+=sum(q*bars[t]["dividend"] for t,q in prior_positions.items())
    b["cash"]-=sum(-q*bars[t]["open"]*BORROW*days/365
                   for t,q in prior_positions.items() if q<0)
    nav=b["cash"]+sum(q*bars[t]["close"] for t,q in b["positions"].items())
    nav+=mktx.verified_amount(slot, b, day) + cash_rights.value(b, day)
    if not math.isfinite(nav) or nav<=0 or b["cash"]<0:
        raise ValueError("Invalid recovered NAV")
    execution=(_opening_result(observed) if observed else
               {"status":"cancelled" if pending else "no_pending_order",
                "target_count":len(pending["weights"]) if pending else 0,
                "fills":0,"reason":"expired_window_mark_only"})
    if pending:
        execution["signal_sha256"]=pending["sha256"]
    b["history"].append({"date":day,"nav":nav,"source_sha256":source["effective_sha256"],
                         "opening_execution":execution,
                         "late_mark_only":True,"recorded_at_utc":now.isoformat()})
    b.update(last_session=day,pending=None,status="marked_no_new_signal",
             diagnostic=("recovered_close_preserved_observed_open" if observed else
                         "missed_session_mark_only_no_retroactive_orders"))
    return b


def run(now=None):
    now=now or datetime.now(timezone.utc)
    # During an open exchange session the shared eligibility helper correctly
    # refuses the prior day's expired decision window. Treat that expected
    # pre-close state as waiting, not a failure or a backdated launch.
    try:
        session=eligible_session(now)
    except ValueError as exc:
        if str(exc) != "La siguiente apertura ya ocurrió; no crear señal retrospectiva":
            raise
        return {"status":"waiting_for_next_eligible_close"}
    if session is None or session<START:
        return {"status":"awaiting_inaugural_close"}
    dates,previous,next_session,next_open=dates_for(session)
    if now>=next_open: raise ValueError("Missed causal decision window")
    symbols,_=load_universe(ROOT/"weekly_ml/universe_sp500_2026-09-29.csv")
    if len(symbols)!=503: raise ValueError("Wrong frozen universe")
    universe=set(symbols)|{"SPY"}
    snapshots=[load_effective(ROOT/"market_data/snapshots",d) for d in dates]
    if any(datetime.fromisoformat(s["last_captured_at_utc"].replace("Z","+00:00"))>now
           for s in snapshots): raise ValueError("Snapshot unavailable at decision time")
    panel=panel_from_snapshots(snapshots,universe)
    hashes=[{"session":d,"sha256":s["effective_sha256"],"view_sha256":s["view_sha256"]}
            for d,s in zip(dates,snapshots)]
    state=json.loads(STATE.read_text())
    validate(state)
    updated=copy.deepcopy(state)
    for slot,b in state["books"].items():
        if b["last_session"]==session: continue
        try:
            recovered=b
            if b["last_session"] and b["last_session"]!=previous:
                missed=[d for d in dates if b["last_session"]<d<session]
                if not missed or missed[-1]!=previous or len(missed)>3:
                    raise ValueError("Session gap outside bounded mark-only recovery")
                for day in missed:
                    recovered=recover_missed_mark(slot,recovered,day,now,snapshots[dates.index(day)])
            updated["books"][slot]=advance_book(slot,recovered,session,previous,next_session,now,
                                               snapshots[-1],hashes,panel,universe)
        except ValueError as exc:
            updated["books"][slot]["status"]="blocked"
            updated["books"][slot]["diagnostic"]=str(exc)
    validate(updated)
    if updated!=state: _write(STATE,updated)
    return {"status":"cohort_checked","session":session,"history_coverage":len(panel)-("SPY" in panel),
            "books":{k:{"status":v["status"],"last_session":v["last_session"],
                        "trades":len(v["trades"])} for k,v in updated["books"].items()}}

if __name__=="__main__":
    print(json.dumps(run(),sort_keys=True))
