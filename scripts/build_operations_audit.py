#!/usr/bin/env python3
"""Generate an auditable, read-only per-strategy operations extract.

Only previously committed real paper ledgers and dated OHLC snapshots are read.
No market data is downloaded; missing fills, decisions and prices remain missing.
Inferred holds are visibly identified and are NOT original trading decisions.
"""
from __future__ import annotations
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SIDES = {"buy", "sell"}

def read(path):
    file = ROOT / path
    if not file.is_file() or file.stat().st_size == 0:
        return None, None
    raw = file.read_bytes()
    try:
        return json.loads(raw), hashlib.sha256(raw).hexdigest()
    except (ValueError, UnicodeDecodeError):
        return None, None

def number(n):
    return float(n) if isinstance(n, (float, int)) and not isinstance(n, bool) and 0 < n < 10**8 else None

def date(value):
    return value if isinstance(value, str) and len(value) == 10 and value[4] == "-" and value[7] == "-" else None

def clean_ticker(s):
    if not isinstance(s, str) or not s or len(s) > 14:
        return None
    return s if all(ch.isupper() or ch.isdigit() or ch in ".-" for ch in s) else None

def price_history(snapshot_root=None):
    # Apply the same authenticated, symbol-filtered view used by the paper
    # engines. Raw snapshots may contain suspended symbols, while recovered
    # bars live in their hash-linked revisions rather than the original file.
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from market_data.revisions import load_effective, revision_dir

    snapshot_root = Path(snapshot_root) if snapshot_root is not None else ROOT / "market_data/snapshots"
    observations = defaultdict(list)
    for file in sorted((snapshot_root / "XNYS").glob("????-??-??.json")):
        day = file.stem
        try:
            effective = load_effective(snapshot_root, day)
            source_hash = hashlib.sha256(file.read_bytes()).hexdigest()
            origins = {ticker: source_hash for ticker in effective["base"]["bars"]}
            for revision in effective["revision_hashes"]:
                path = revision_dir(snapshot_root, day) / (revision + ".json")
                raw = path.read_bytes()
                for ticker in json.loads(raw)["bars"]:
                    origins[ticker] = hashlib.sha256(raw).hexdigest()
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            # Never silently fall back to unverified raw rows.
            continue
        for ticker, bar in effective["bars"].items():
            if clean_ticker(ticker) and isinstance(bar, dict):
                close = number(bar.get("close"))
                if close is not None:
                    observations[ticker].append({"date":day, "price":close,
                                                 "low":number(bar.get("low")),
                                                 "high":number(bar.get("high")),
                                                 "source":"dated_market_close", "snapshot_sha256":origins[ticker],
                                                 "effective_sha256":effective["effective_sha256"],
                                                 "view_sha256":effective["view_sha256"]})
    return {key: sorted(vals, key=lambda a:a["date"]) for key, vals in observations.items()}

def rule_reason(event, score=None):
    """Describe only stored decision fields, never invent latent rationale."""
    code = event.get("reason") or event.get("exit_reason")
    signals = {
        "monthly_rebalance":"Rebalanceo mensual documentado en el libro paper.",
        "monthly_rotation":"Rotación mensual documentada en el libro paper.",
        "next_open":"Ejecución a la apertura posterior a la señal.",
        "close_signal":"Señal al cierre del día anterior; ejecución posterior registrada.",
        "signal_next_open":"Orden ejecutada tras señal al cierre anterior.",
        "stop":"Salida por nivel stop registrado.",
        "target":"Salida por objetivo de precio registrado.",
        "STOP":"Salida al alcanzar el límite de pérdida.",
        "TARGET":"Salida al alcanzar el objetivo de precio.",
        "STOP_OBSERVED":"La cotización observada alcanzó el límite de pérdida.",
        "TARGET_OBSERVED":"La cotización observada alcanzó el objetivo de precio.",
        "SIGNAL_NEXT_OPEN":"Salida en la siguiente apertura tras una señal de venta.",
        "stop_forward_observed":"La cotización observada alcanzó el límite de pérdida.",
        "target_forward_observed":"La cotización observada alcanzó el objetivo de precio.",
        "portfolio_stop_next_open":"La cartera alcanzó su límite de pérdida y se cerró en la siguiente apertura.",
        "portfolio_stop_at_week_end":"La cartera alcanzó su límite de pérdida al terminar la semana.",
        "week_end":"Salida programada para el último día de bolsa de la semana.",
        "week_end_observed_preclose":"Salida semanal programada con cotización observada antes del cierre.",
        "outage_recovery_next_open":"Salida en la primera apertura habilitada después de quedar pendiente por falta de cotización.",
    }
    if isinstance(code, str) and code:
        phrase = signals.get(code, "Motivo literal del registro: "+code[:80])
        basis = "recorded"
    else:
        phrase = "Motivo específico no documentado en el libro paper."
        basis = "not_recorded"
    if isinstance(score, dict):
        labels = {
            "composite_score":"puntuación global",
            "capital_scarcity_score":"escasez de capital",
            "quality_score":"calidad",
            "valuation_score":"valoración",
            "inflection_votes":"votos de inflexión",
            "dislocation_score":"dislocación",
            "capital_allocation_score":"asignación de capital",
            "catalyst_votes":"catalizadores",
        }
        parts = [label+" "+str(score[k]) for k,label in labels.items()
                 if isinstance(score.get(k), (float,int))]
        if parts:phrase += " Señal original: "+", ".join(parts[:7])+"."
    return phrase, basis

def selected_scores(ledger):
    scored = {}
    for signal in ledger.get("signals",[]) if isinstance(ledger.get("signals"),list) else []:
        fill_date = signal.get("expected_fill_session")
        if not date(fill_date):continue
        for candidate in signal.get("selected",[]) or []:
            ticker=clean_ticker(candidate.get("ticker"))
            if ticker:scored[fill_date,ticker] = candidate
    return scored

def add_event(target, day, side, ticker, price=None, quantity=None, reason=None,
              basis="not_recorded", origin="executed_ledger", signal_date=None,
              price_basis=None, fee=None):
    if not date(day) or not clean_ticker(ticker):
        return
    target[day].append({
        "ticker":ticker,"side":side,"price":number(price),"quantity":number(quantity),
        "reason":reason or "Motivo individual no documentado.","reason_basis":basis,
        "evidence":origin,"signal_date":date(signal_date),
        "price_basis":price_basis or ("book_fill" if number(price) else "not_recorded"),
        "fee":float(fee) if isinstance(fee,(int,float)) and not isinstance(fee,bool) and 0<=fee<10**8 else None
    })


def corporate_events(ledger):
    """Return original corporate conversion records, never exchange trades."""
    events=[]
    for item in ledger.get("events",[]):
        if not isinstance(item,dict) or item.get("type")!="corporate_merger_entitlement":
            continue
        parts=str(item.get("action_id","")).split("_")
        if len(parts)<3:continue
        previous,successor=clean_ticker(parts[0]),clean_ticker(parts[1])
        if item.get("action_id") in {"AES_CASH_2026-12-02", "TECH_CASH_2026-12-02", "MKTX_CASH_2026-12-18"}:
            successor=None  # Cash consideration is not a successor security.
        original=item.get("original_position")
        if not previous or (not successor and parts[1] != "CASH") or not isinstance(original,dict) or not date(item.get("date")):
            continue
        if number(original.get("shares")) is None or number(original.get("entry_price")) is None:
            continue
        events.append((previous,successor,item))
    return events

def classic_execution_prices(ledger, *, fees=None):
    """Resolve classic buy/sell fills from verifiable book data and fee math.

    A converted predecessor's original_position retains its real entry fill.
    Closed trades store gross cost and net proceeds; recover price only when
    matching a unique executed buy with shares and a documented commission.
    Missing or ambiguous information is deliberately not guessed.
    """
    out={}
    positions=ledger.get("positions",{})
    if not isinstance(positions,dict):positions={}
    for ticker,position in positions.items():
        if not isinstance(position,dict):continue
        entry=date(position.get("entry_date"))
        price=number(position.get("entry_price"))
        if entry and price and clean_ticker(ticker):
            out[(entry,ticker,"buy")]=(price,"position_entry")
    for old,new,change in corporate_events(ledger):
        pos=change["original_position"]
        entry=date(pos.get("entry_date"))
        if entry:
            out[(entry,old,"buy")]=(number(pos["entry_price"]),"corporate_original_entry")
    configuration,_=read("classic_sp500/config.json")
    if not isinstance(configuration,dict):return out
    commission=(configuration.get("execution") or {}).get("commission")
    if not isinstance(commission,(int,float)) or isinstance(commission,bool) or not 0<=commission<.05:
        return out
    buys=defaultdict(list)
    sells=defaultdict(list)
    splits=defaultdict(list)
    for event in ledger.get("events",[]):
        if not isinstance(event,dict):continue
        ticker=clean_ticker(event.get("ticker"))
        if not ticker or not date(event.get("date")):continue
        if event.get("type")=="buy" and number(event.get("shares")):
            buys[(event["date"],ticker)].append(number(event["shares"]))
        if event.get("type")=="sell":
            sells[(event["date"],ticker)].append(event)
        if event.get("type")=="split":
            splits[ticker].append(event["date"])

    # Recover exact accounting fees only where the original cost/proceeds and
    # a unique fill quantity reconcile with the documented commission.
    # This is read-only evidence enrichment, never a new ledger transaction.
    def remember_fee(key, qty, price, amount):
        if fees is None or not number(qty) or not number(price):
            return
        expected=qty*price*commission
        if amount>=-1e-8 and abs(amount-expected)<=max(1e-7,expected*1e-8):
            fees[key]=(max(0.0,amount),qty,price)

    candidates=list(positions.items())+[(old,change["original_position"])
                                      for old,new,change in corporate_events(ledger)]
    for ticker,position in candidates:
        if not isinstance(position,dict):continue
        entry=date(position.get("entry_date"))
        qty=number(position.get("shares"))
        price=number(position.get("entry_price"))
        cost=number(position.get("cost"))
        records=buys.get((entry,ticker),[])
        if (entry and qty and price and cost and len(records)==1 and
                abs(records[0]-qty)<1e-7 and not any(entry<split for split in splits[ticker])):
            remember_fee((entry,ticker,"buy"),qty,price,cost-qty*price)
    trades=[t for t in ledger.get("trades",[]) if isinstance(t,dict)]
    entry_counts=defaultdict(int)
    exit_counts=defaultdict(int)
    for trade in trades:
        entry_counts[(date(trade.get("entry_date")),clean_ticker(trade.get("ticker")))]+=1
        exit_counts[(date(trade.get("exit_date")),clean_ticker(trade.get("ticker")))]+=1
    for trade in trades:
        if not isinstance(trade,dict):continue
        ticker=clean_ticker(trade.get("ticker"))
        entry=date(trade.get("entry_date"));exit_day=date(trade.get("exit_date"))
        if not ticker or not entry or not exit_day or entry>=exit_day:continue
        records=buys[(entry,ticker)]
        if len(records)!=1:continue
        if any(entry<split<=exit_day for split in splits[ticker]):continue
        qty=records[0]
        cost=number(trade.get("entry_cost"))
        proceeds=number(trade.get("proceeds"))
        dividends=trade.get("dividends")
        pnl=trade.get("net_pnl")
        if cost is None or proceeds is None:continue
        if isinstance(dividends,(int,float)) and isinstance(pnl,(int,float)):
            if abs((proceeds+dividends-cost)-pnl)>max(1e-5,abs(pnl)*1e-8):
                continue
        # Gross buy cost includes commission; net sell proceeds exclude it.
        if (entry,ticker,"buy") not in out:
            out[(entry,ticker,"buy")]=(cost/qty/(1+commission),"trade_entry_cost_derived")
        out[(exit_day,ticker,"sell")]=(proceeds/qty/(1-commission),"trade_net_proceeds_derived")
        # A classical sale liquidates the complete holding. Do not recover a
        # fee if multiple trades or ambiguous events share the same key.
        sale_rows=sells[(exit_day,ticker)]
        if (entry_counts[(entry,ticker)]==1 and exit_counts[(exit_day,ticker)]==1
                and len(sale_rows)==1):
            raw_sale_qty=sale_rows[0].get("shares")
            sale_qty=number(raw_sale_qty)
            if raw_sale_qty is None or (sale_qty is not None and abs(sale_qty-qty)<1e-7):
                buy_price=out[(entry,ticker,"buy")][0]
                sale_price=out[(exit_day,ticker,"sell")][0]
                remember_fee((entry,ticker,"buy"),qty,buy_price,cost-qty*buy_price)
                remember_fee((exit_day,ticker,"sell"),qty,sale_price,qty*sale_price-proceeds)
    return out

GENETIC_LEDGER = "AGENTE/genetic_invest_agent/registro_historico/diario_portfolio_forward_2026-10-12.json"
MODELLED_EXIT_BASES = {"historical_week_close_proxy", "historical_day_close_proxy", "historical_simulation"}


def timesfm_fees(ledger, source):
    """Reconcile observed EUR fills with a unique capitalized cost or net receipt."""
    config = {"timesfm_state/ledger.json": "config.json",
              "timesfm_daily_state/ledger.json": "config-daily.json"}.get(source)
    if not config:
        return {}
    policy, _ = read("timesfm_strategy/" + config)
    rate = number(((policy or {}).get("execution") or {}).get("commission"))
    if not rate or rate >= .05:
        return {}

    # The open position is replaced by a round trip on sale. Match both
    # representations without counting partial or duplicated lots twice.
    amounts = defaultdict(list)
    for ticker, pos in (ledger.get("positions") or {}).items():
        if isinstance(pos, dict):
            amounts[date(pos.get("entry_date")), ticker, "buy"].append(
                (pos.get("shares"), pos.get("cost_eur"), pos.get("entry_price_eur")))
    for trade in ledger.get("trades") or []:
        if not isinstance(trade, dict):
            continue
        ticker = clean_ticker(trade.get("ticker"))
        qty = trade.get("shares_at_exit", trade.get("shares"))
        cost = trade.get("buy_cost_eur", trade.get("entry_cost_eur"))
        proceeds = trade.get("sell_proceeds_eur", trade.get("sale_eur"))
        amounts[date(trade.get("entry_date")), ticker, "buy"].append((qty, cost, None))
        amounts[date(trade.get("exit_date")), ticker, "sell"].append((qty, proceeds, None))

    events = defaultdict(list)
    for event in ledger.get("events") or []:
        if isinstance(event, dict):
            side = event.get("event", event.get("type"))
            if side in SIDES:
                events[date(event.get("date")), clean_ticker(event.get("ticker")), side].append(event)
    fees = {}
    for key, matches in events.items():
        day, ticker, side = key
        if not day or not ticker or len(matches) != 1 or len(amounts[key]) != 1:
            continue
        event = matches[0]
        mode = "forward_observed_paper" if side == "buy" else "forward_observed_preclose"
        if event.get("execution") != mode:
            continue
        qty, amount, entry_price = amounts[key][0]
        price = number(event.get("price_eur", event.get("entry_eur")))
        if not price or not number(qty) or not number(amount):
            continue
        if number(event.get("price", price)) != price or number(event.get("quantity", qty)) != qty:
            continue
        if entry_price is not None and number(entry_price) != price:
            continue
        if (side == "buy" or "shares" in event) and number(event.get("shares")) != qty:
            continue
        gross = qty * price
        fee = amount - gross if side == "buy" else gross - amount
        # The configured rate is a cross-check, never a substitute for evidence.
        if fee >= 0 and abs(fee - gross * rate) <= max(1e-8, gross * rate * 1e-9):
            fees[key] = fee
    return fees


def normalize_ledger(ledger, source):
    """Return dated executed actions; do not present unfilled signals as purchases."""
    out=defaultdict(list)
    score_map=selected_scores(ledger)
    classic_fees={}
    eur_fees=timesfm_fees(ledger,source)
    classic_prices=classic_execution_prices(ledger,fees=classic_fees) if source=="classic_sp500_state/ledger.json" else {}
    # A successor inherits the predecessor's accounting date. On liquidation
    # that date is not a second purchase. An actual buy event still wins.
    inherited_entries={}
    if source=="classic_sp500_state/ledger.json":
        for _,successor,change in corporate_events(ledger):
            entry=date(change["original_position"].get("entry_date"))
            prior=change.get("prior_successor_position")
            if entry and successor and (number(change.get("successor_whole_shares")) or 0)>0:
                if isinstance(prior,dict) and date(prior.get("entry_date")):
                    entry=min(entry,prior["entry_date"])
                inherited_entries[successor,entry]=change["date"]
    events=ledger.get("events") or []
    monthly=source in {"capital_cycle_state/ledger.json","buy_the_dip_state/ledger.json"}
    monthly_signals={signal.get("date"):signal for signal in (ledger.get("signals") or [])
                     if monthly and isinstance(signal,dict) and date(signal.get("date"))}
    monthly_fills={event.get("date"):monthly_signals.get(event.get("signal_date")) for event in events
                   if monthly and isinstance(event,dict) and event.get("type")=="rebalance_filled"}
    timed_sources={
        "weekly_ml_state/ledger.json":"weekly_ml/paper.py",
        "timesfm_state/ledger.json":"timesfm_strategy/run.py",
        "timesfm_daily_state/ledger.json":"timesfm_strategy/daily_run.py",
        "tfm_state/ledger.json":"tfm_shadow/paper.py",
    }
    daily=source in {"timesfm_daily_state/ledger.json","tfm_state/ledger.json"}

    def exit_policy(item, event):
        if item["side"]!="sell":return
        execution=event.get("execution")
        if source=="weekly_ml_daily_state/ledger.json" and execution=="simulated_week_close":
            item["price_basis"]="historical_week_close_proxy"
            receipt=event.get("contingency")
            if isinstance(receipt,dict) and receipt.get("policy")=="weekly_exit_contingency_v1":
                item.update(reason="Contingencia: salida semanal obligatoria no observada; cierre OHLC de la sesión prevista, con costes. No es un fill contemporáneo.",
                            reason_basis="engine_rule",rule_source="weekly_ml/daily.py",
                            contingency={k:receipt[k] for k in ("policy","scheduled_session","recorded_at_utc","raw_close","source","bar_sha256")})
                return
        if item["reason_basis"]!="not_recorded":return
        if source=="weekly_ml_daily_state/ledger.json":
            if execution=="simulated_week_close":
                item.update(reason="La regla cerró todas las posiciones al terminar la semana. "
                                   "La venta se calculó con el precio de cierre archivado.",
                            reason_basis="engine_rule",rule_source="weekly_ml/daily.py")
            elif execution=="observed_preclose_paper":
                item.update(reason="Liquidación de la cartera semanal con cotización observada. "
                                   "Las posiciones pendientes salen en la primera sesión habilitada con precio válido.",
                            reason_basis="engine_rule",rule_source="scripts/forward_weekly_ml_settlement.py")
            return
        if source not in timed_sources:return
        observed=execution=="forward_observed_preclose"
        period="sesión en que se abrió la posición" if daily else "semana bursátil"
        item.update(reason="Salida programada al final de la "+period+". "+
                           ("Se usó una cotización observada antes del cierre." if observed else
                            "La venta se calculó con el precio de cierre archivado."),
                    reason_basis="engine_rule",
                    rule_source="timesfm_strategy/forward_execution.py" if observed else timed_sources[source])
        if not observed:
            item["price_basis"]="historical_day_close_proxy" if daily else "historical_week_close_proxy"
    if isinstance(events,list):
        for event in events:
            if not isinstance(event,dict):continue
            action=event.get("type") if event.get("type") in SIDES else (
                event.get("side") if event.get("type")=="fill" else
                event.get("event") if event.get("event") in SIDES else None)
            if action in SIDES:
                day=date(event.get("date")) or date(event.get("fill_date"))
                ticker=clean_ticker(event.get("ticker"))
                score=score_map.get((day,ticker))
                reason,basis=rule_reason(event,score)
                qty=event.get("quantity",event.get("shares"))
                pr=event.get("price",event.get("price_eur",event.get("entry_eur")))
                signal_date=event.get("signal_date")
                rebalance=monthly_fills.get(day)
                if action=="sell" and rebalance and event.get("reason") in {"monthly_rebalance","monthly_rotation"}:
                    targets=rebalance.get("target_weights")
                    if isinstance(targets,dict):
                        reason=("El rebalanceo mensual redujo el peso previsto de la acción." if targets.get(ticker,0)>0
                                else "La acción quedó fuera de la cartera elegida en el rebalanceo mensual.")
                        signal_date=rebalance["date"]
                price_basis="book_fill" if number(pr) else "not_recorded"
                recovered=classic_prices.get((day,ticker,action))
                if pr is None and recovered:
                    pr,price_basis=recovered
                if pr is None and action=="buy":
                    holding=ledger.get("positions",{}).get(ticker)
                    if isinstance(holding,dict) and holding.get("entry_date")==day:
                        pr=holding.get("entry_price",holding.get("entry_price_eur"))
                        if number(pr):price_basis="position_entry"
                fee=event.get("fee")
                if fee is None:
                    fee=eur_fees.get((day,ticker,action))
                recovered_fee=classic_fees.get((day,ticker,action))
                if fee is None and recovered_fee and number(pr):
                    amount,verified_qty,verified_price=recovered_fee
                    if (abs(pr-verified_price)<=max(1e-8,verified_price*1e-9) and
                            (qty is None and action=="sell" or
                             number(qty) is not None and abs(qty-verified_qty)<1e-7)):
                        fee=amount
                        if qty is None and action=="sell":qty=verified_qty
                add_event(out,day,action,ticker,pr,qty,reason,basis,source,
                          signal_date,price_basis=price_basis,fee=fee)
                if day and ticker:exit_policy(out[day][-1],event)
    # Closed trades with explicit entry/exit prices are a separate, verifiable
    # representation; skip them if corresponding event rows already exist.
    trades=ledger.get("trades") or []
    if source=="tfg_state/ledger.json":
        trades=[{**pos,"exit_reason":trade.get("exit_reason"),"signal_date":trade.get("signal_date"),
                 "execution":"historical_ahp_simulation",
                 "buy_commission":pos.get("buy_fee"),"sell_commission":pos.get("sell_fee")}
                for trade in trades if isinstance(trade,dict) and trade.get("status")=="settled"
                for pos in trade.get("positions",[]) if isinstance(pos,dict)]
    if isinstance(trades,list):
        for trade in trades:
            if not isinstance(trade,dict):continue
            ticker=clean_ticker(trade.get("ticker"))
            if source==GENETIC_LEDGER:
                when=date(trade.get("session"));side=str(trade.get("side", "")).lower()
                if ticker and when and side in SIDES and number(trade.get("fill")) and number(trade.get("shares")):
                    reason,basis=rule_reason(trade)
                    add_event(out,when,side,ticker,trade["fill"],trade["shares"],reason,basis,source,
                              fee=trade.get("fee"),price_basis="historical_simulation" if side=="sell" and
                              trade.get("execution")!="forward_observed_paper" else None)
                continue
            same_day=trade.get("date") if source=="tfm_state/ledger.json" else None
            entry=date(trade.get("entry_date") or trade.get("first_session") or same_day)
            leave=date(trade.get("exit_date") or trade.get("last_session") or same_day)
            if ticker is None:continue
            for when,side,price in ((entry,"buy",trade.get("buy_price",trade.get("entry_price"))),
                                    (leave,"sell",trade.get("sell_price",trade.get("exit_price")))):
                if not when:
                    continue
                conversion=inherited_entries.get((ticker,entry))
                if side=="buy" and conversion and leave and conversion<=leave:
                    continue
                qty=number(trade.get("quantity") or trade.get("shares") or trade.get("shares_at_exit"))
                existing=[x for x in out[when] if x["ticker"]==ticker and x["side"]==side]
                if existing:
                    if len(existing)==1 and side=="sell" and source in timed_sources and existing[0]["quantity"] is None:
                        existing[0]["quantity"]=qty
                        if existing[0]["signal_date"] is None:existing[0]["signal_date"]=date(trade.get("signal_date"))
                    continue
                note=(trade.get("reason") or trade.get("exit_reason")) if side=="sell" else trade.get("entry_reason")
                entry_score=trade.get("score") or trade.get("predicted_return")
                reason,basis=rule_reason({"reason":note})
                if side=="buy" and isinstance(entry_score,(int,float)):
                    reason += " Señal guardada: puntuación de selección "+str(round(float(entry_score),6))+"."
                add_event(out,when,side,ticker,price,qty,reason,basis,
                          source+"/closed_trade",trade.get("signal_date"),
                          fee=trade.get("buy_commission" if side=="buy" else "sell_commission"),
                          price_basis="historical_simulation" if side=="sell" and
                          trade.get("execution")=="historical_ahp_simulation" else None)
                exit_policy(out[when][-1],trade)
    # AHP native paper fills are kept in forward_book, intentionally separate
    # from the historical TFG equity/trades. The public operations audit must
    # consume their actual observed journal, not guess trades from NAV changes.
    if source == "tfg_state/ledger.json":
        forward = ledger.get("forward_book")
        observed_books = [(trade.get("source_evidence"), trade, "/trades/source_evidence")
                          for trade in (ledger.get("trades") or [])
                          if isinstance(trade, dict) and trade.get("status")=="settled_forward_observed"]
        if isinstance(forward, dict) and forward.get("status") in ("open", "closed"):
            observed = forward.get("operations")
            if not isinstance(observed, list):
                raise ValueError("AHP forward operations journal missing")
            if forward["status"] == "closed":
                closed = forward.get("closed_trade")
                if (not isinstance(closed, dict)
                        or closed.get("status") != "settled_forward_observed"
                        or closed.get("source_evidence") != observed):
                    raise ValueError("AHP closed trade and native observations disagree")
            observed_books.append((observed, {**forward, **(forward.get("closed_trade") or {})},
                                   "/forward_book/operations"))
        for observed, trade, evidence_path in observed_books:
            if not isinstance(observed,list):raise ValueError("AHP forward operations journal missing")
            for fill in observed:
                if not isinstance(fill, dict) or fill.get("execution") != "forward_observed_paper":
                    continue
                day, ticker, side = date(fill.get("date")), clean_ticker(fill.get("ticker")), fill.get("side")
                price, qty = number(fill.get("price")), number(fill.get("quantity"))
                fee = fill.get("fee")
                if (not day or not ticker or side not in SIDES or
                        price is None or qty is None or
                        not isinstance(fee, (int, float)) or isinstance(fee, bool)
                        or not 0 <= fee < 10**8 or
                        not isinstance(fill.get("idempotency_key"), str)
                        or not fill["idempotency_key"].startswith("IL-037:" + day + ":")
                        or not isinstance(fill.get("lock_sha256"), str)
                        or len(fill["lock_sha256"]) != 64
                        or not all(c in "0123456789abcdef" for c in fill["lock_sha256"])
                        or not isinstance(fill.get("source_commit"), str)
                        or len(fill["source_commit"]) != 40
                        or not all(c in "0123456789abcdef" for c in fill["source_commit"])
                        or not all(isinstance(fill.get(field), str) and fill[field].endswith("Z")
                                   for field in ("quote_at_utc", "observed_at_utc"))):
                    raise ValueError("AHP forward fill lacks independently recorded provenance")
                match = next((x for x in out[day] if x["ticker"] == ticker and x["side"] == side), None)
                if match:
                    if (match["price"] != price or match["quantity"] != qty or
                            match.get("fee") != fee):
                        raise ValueError("Conflicting historical and observed AHP transaction")
                    continue
                reason,basis = (("Compra paper observada desde la selección AHP congelada.", "recorded")
                                if side=="buy" else rule_reason({"reason":trade.get("exit_reason")}))
                add_event(out, day, side, ticker, price, qty, reason, basis,
                          source + evidence_path, trade.get("signal_date"),
                          price_basis="book_fill", fee=fee)
    return out


# These descriptions are grounded in the public classic engine source. They
# describe policy, not a retrospectively invented per-ticker signal decision.
CLASSIC_POLICY = {
    "benchmark_spy": "Referencia SPY: compra una vez y mantiene la exposición mientras no se registre salida.",
    "buy_hold_equal_weight": "Equiponderación: compra componentes elegibles que aún no mantiene y no emite ventas ordinarias.",
    "genetic_frozen": "Reglas genéticas congeladas: el motor evalúa señales al cierre y puede cerrar posiciones por señal, stop u objetivo.",
    "ema_rsi_fixed": "Regla EMA/RSI: evaluación de tendencia y fortaleza relativa al cierre; ejecución posterior de señales y controles stop/objetivo.",
    "macd_12_26_9": "Regla MACD 12/26/9: cruces de tendencia al cierre, con ejecución posterior y controles stop/objetivo.",
    "rsi_reversion_14": "Regla RSI 14: selección por reversión a la media y salidas por señal o controles de riesgo.",
    "bollinger_breakout_20": "Regla Bollinger 20: ruptura de bandas, salida por señal o controles de riesgo.",
    "turtle_20_10_long": "Regla Turtle 20/10: ruptura de canal con posible salida por la ventana de mínimos.",
    "ichimoku_weekly_9_26_52": "Ichimoku semanal 9/26/52. Último cierre XNYS de la semana y protecciones diarias.",
    "ichimoku_9_26_52": "Ichimoku diario 9/26/52. Cruce alcista o ruptura de la nube con confirmación de tendencia y Chikou.",
    "turtle_55_20_long": "Regla Turtle 55/20: ruptura de canal con posible salida por la ventana de mínimos.",
}
def classic_model(source,key):
    if source == "classic_sp500_state/ledger.json" and key in CLASSIC_POLICY:
        return key
    return None

def explain_classic_buy(model, event):
    name = CLASSIC_POLICY[model]
    return ("Ejecución acreditada por el libro. Política de entrada del motor: " + name +
            " Las órdenes se congelan tras el cierre y se ejecutan en una apertura posterior."
            " El registro no conserva la lectura exacta del indicador de este ticker que motivó la orden.")

def explain_classic_hold(model,ticker,day,position,price_point,is_latest,*,converted=False):
    policy=CLASSIC_POLICY[model]
    original=bool(isinstance(position,dict) and
                  position.get("basis_origin")=="corporate_conversion_no_purchase")
    source_text=("La posición incluye acciones recibidas por conversión corporativa. " if original or converted else
                 "La posición procede de las compras ejecutadas. ")
    text=(source_text+"No se ejecutó ninguna venta de " + ticker +
          " en esta sesión. Regla del motor: " + policy +
          " Esta fila es continuidad contable, no una señal explícita de MANTENER.")
    # The published ledger's current risk thresholds are NOT historical unless
    # the observation matches its final session; do not project backwards.
    if is_latest and isinstance(position,dict):
        stop=number(position.get("stop"))
        target=number(position.get("target"))
        if stop is not None or target is not None:
            parts=[]
            if stop is not None:parts.append("stop vigente " + ("%.3f" % stop).replace(".", ","))
            if target is not None:parts.append("objetivo vigente " + ("%.3f" % target).replace(".", ","))
            text+=" Umbrales documentados para este último cierre: "+", ".join(parts)+"."
            if price_point:
                low=price_point.get("low")
                high=price_point.get("high")
                if low is not None and high is not None:
                    if (stop is None or low>stop) and (target is None or high<target):
                        text+=(" Rango de mercado observado " + ("%.3f" % low).replace(".", ",") +
                               "–" + ("%.3f" % high).replace(".", ",") +
                               ": no cruzó esos umbrales en esta sesión.")
                    else:
                        text+=(" El rango observado cruzó un umbral o no permite"
                                " descartar su activación; revisar la ejecución"
                                " y la secuencia de órdenes.")
    return text[:950]

def equity_days(ledger):
    values=ledger.get("equity") or []
    if isinstance(values,list):
        return sorted({x["date"] for x in values if isinstance(x,dict) and date(x.get("date"))})
    return []

def source_for(source_id):
    if source_id=="capital_cycle_inflection_2026":
        return "capital_cycle_state/ledger.json",None
    if source_id=="buy_the_dip_corpus_2026_v0":
        return "buy_the_dip_state/ledger.json",None
    if source_id.startswith("classic_sp500_"):
        return "classic_sp500_state/ledger.json",source_id.removeprefix("classic_sp500_")
    weekly_aliases={"arima":"arima_return","lstm":"lstm_return","mlp":"mlp_return","ensemble":"ensemble_consensus"}
    if source_id.startswith("weekly_legacy_weekly_ml_"):
        suffix=source_id.removeprefix("weekly_legacy_weekly_ml_").removesuffix("_2026")
        return "weekly_ml_state/ledger.json",weekly_aliases.get(suffix,suffix)
    if source_id.startswith("weekly_ml_"):
        suffix=source_id.removeprefix("weekly_ml_").removesuffix("_2026")
        return "weekly_ml_daily_state/ledger.json",weekly_aliases.get(suffix,suffix)
    if source_id in ("timesfm_2p5_eur_paper","timesfm_spy_eur"):
        return "timesfm_state/ledger.json",("timesfm" if source_id=="timesfm_2p5_eur_paper" else "benchmark_spy")
    if source_id in ("timesfm_2p5_daily_eur_paper","timesfm_daily_spy_eur"):
        return "timesfm_daily_state/ledger.json",("timesfm_daily" if source_id=="timesfm_2p5_daily_eur_paper" else "benchmark_spy")
    if source_id=="genetic_sp500_legacy":
        return GENETIC_LEDGER,None
    if source_id=="tfg_corrected_2026":
        return "tfg_state/ledger.json",None
    if source_id.startswith("tfm_") and source_id.endswith("_2023"):
        return "tfm_state/ledger.json",source_id[4:-5]
    if source_id in ("benchmark_spy","buy_hold_equal_weight","ema_rsi_fixed",
                     "genetic_frozen","macd_12_26_9","rsi_reversion_14",
                     "bollinger_breakout_20","turtle_20_10_long","turtle_55_20_long"):
        return "paper_state/state.json",source_id
    return None,None

def source_book(doc,source,key):
    if not isinstance(doc,dict):return None
    if source=="paper_state/state.json":return (doc.get("strategies") or {}).get(key)
    if source=="classic_sp500_state/ledger.json":return (doc.get("books") or {}).get(key)
    if source in ("timesfm_state/ledger.json","timesfm_daily_state/ledger.json"):return (doc.get("books") or {}).get(key)
    if source=="weekly_ml_state/ledger.json":return (doc.get("strategies") or {}).get(key)
    if source=="weekly_ml_daily_state/ledger.json":return (doc.get("strategies") or {}).get(key)
    if source=="tfm_state/ledger.json":return (doc.get("models") or {}).get(key)
    return doc

def signal_book(source_id, book, source, parent, *, read_source=read):
    """Read admitted paper orders without exposing forecasts or position sizes."""
    if source_id in ("timesfm_2p5_daily_eur_paper", "timesfm_daily_spy_eur"):
        source = "timesfm_daily_state/ledger.json"
        parent, _ = read_source(source)
        key = "timesfm_daily" if source_id == "timesfm_2p5_daily_eur_paper" else "benchmark_spy"
        book = (parent or {}).get("books", {}).get(key)
    elif source_id == "genetic_sp500_legacy":
        source = GENETIC_LEDGER
        book, _ = read_source(source)
        parent = book
    return book, source, parent


def pending_signals(book):
    positions = {ticker for ticker in (book.get("positions") or {}) if clean_ticker(ticker)}
    pending = book.get("pending")
    output = []

    def add(ticker, action, order, *, weight=None, funding=None):
        if not clean_ticker(ticker) or action not in ("buy", "sell", "rebalance", "hold"):
            return
        row = {"ticker": ticker, "action": action,
               "decision_session": date(order.get("signal_date") or order.get("asof")),
               "target_session": date(order.get("expected_fill_session")),
               "limit_price": number(order.get("limit_price")), "target_weight": weight}
        preflight = order.get("cash_preflight")
        if (action == "buy" and isinstance(preflight, dict)
                and preflight.get("mode") in ("cash_reserved", "conditional_on_sales")
                and number(preflight.get("estimated_budget")) is not None):
            row.update(funding=preflight["mode"], estimated_budget=float(preflight["estimated_budget"]))
        elif funding:
            row["funding"] = funding
        output.append(row)

    if isinstance(pending, dict) and isinstance(pending.get("target_weights"), dict):
        targets = {t: w for t, w in pending["target_weights"].items()
                   if clean_ticker(t) and number(w) is not None and w <= 1}
        for ticker in sorted(positions - targets.keys()):
            add(ticker, "sell", pending, weight=0)
        for ticker, weight in sorted(targets.items()):
            add(ticker, "rebalance" if ticker in positions else "buy", pending, weight=weight,
                funding="rebalance_cash")
    elif isinstance(pending, dict) and ("buys" in pending or "sells" in pending):
        for ticker, order in sorted(pending.get("buys", {}).items()):
            add(ticker, "buy", order if isinstance(order, dict) else pending,
                funding="conditional_on_sales" if pending.get("sells") else "available_at_execution")
        for ticker in sorted(pending.get("sells", [])):
            add(ticker, "sell", pending)
    elif isinstance(pending, dict):
        for ticker, order in sorted(pending.items()):
            if isinstance(order, dict):
                add(ticker, order.get("side"), order)
    elif isinstance(pending, list):
        for order in pending:
            if isinstance(order, dict):
                add(order.get("ticker"), order.get("side", "buy"), order)
    weekly = book.get("pending_signal")
    if isinstance(weekly, dict):
        for item in weekly.get("selections", []):
            if isinstance(item, dict):
                add(item.get("ticker"), "buy", weekly)
    for ticker in sorted(positions - {row["ticker"] for row in output}):
        add(ticker, "hold", {})
    return output


ICHIMOKU_KEYS = ("ichimoku_9_26_52", "ichimoku_weekly_9_26_52")


def ichimoku_coverage(parent, key):
    rows = (parent or {}).get("coverage") or []
    if key == "ichimoku_weekly_9_26_52":
        return next((row for row in reversed(rows) if key in row), {})
    return rows[-1] if rows else {}


def analysis_trace(book, source, parent, key):
    """Publish a small projection of recorded evaluations, without raw diagnostics."""
    if source == "classic_sp500_state/ledger.json":
        if key in ICHIMOKU_KEYS:
            latest = ichimoku_coverage(parent, key)
            trace = latest.get(key)
            if not trace:
                return None
            tickers = sorted(set(trace["evaluated"]))
            return {"date": date(latest["date"]), "method": "classic",
                    "rows": [[t, trace["hits"].get(t, "no_trigger"), []] for t in tickers],
                    "excluded": len(trace["missing"])}
        traces = (item for item in reversed(parent.get("coverage", []))
                  if key in item.get("rule_trace", {}).get("hits", {}))
        item = next(traces, None)
        if item:
            evidence = item["rule_trace"]
            hits = evidence["hits"][key]
            rows = [[ticker, hits.get(ticker, "no_trigger"), []]
                    for ticker in evidence["evaluated"] if clean_ticker(ticker)]
            return {"date": date(item.get("date")), "method": "classic", "rows": rows,
                    "excluded": len(item.get("missing", {}))}
    if source == "tfg_state/ledger.json":
        signal = book.get("pending_signal") or {}
        selected = {row.get("ticker") for row in signal.get("selections", [])}
        checks = ("rsi", "macd", "bollinger", "stochastic")
        rows = [[row["ticker"], "selected" if row["ticker"] in selected else
                 "passed" if row.get("technical_pass") is True else "filtered",
                 [name for name in checks if row.get(name + "_pass") is True]]
                for row in signal.get("diagnostics", []) if clean_ticker(row.get("ticker"))]
        if rows:
            ratios = {}
            for record in signal.get("diagnostics", []):
                ticker = clean_ticker(record.get("ticker"))
                if not ticker:
                    continue
                ratios[ticker] = {
                    name: value for name in checks
                    if type(value := record.get(name + "_ratio")) in (int, float) and 0 <= value <= 1
                }
            return {"date": date(signal.get("asof")), "method": "ahp", "rows": rows, "ratios": ratios,
                    "excluded": len(signal.get("market_failures", []))}
    if source in {"capital_cycle_state/ledger.json", "buy_the_dip_state/ledger.json"}:
        signals = book.get("signals") or []
        if signals:
            signal = signals[-1]
            rows = [[row["ticker"], "selected", []] for row in signal.get("selected", [])
                    if clean_ticker(row.get("ticker"))]
            if rows:
                return {"date": date(signal.get("date")), "method": "monthly", "rows": rows,
                        "excluded": None}
    return None


def analysis_coverage(book, source, parent, key, decision):
    """Report the engine's documented denominator and stage, separately from playback."""
    if source == "classic_sp500_state/ledger.json" and key != "benchmark_spy":
        record = ichimoku_coverage(parent, key)
        counts = record.get(key, {}) if key in ICHIMOKU_KEYS else record
        day, eligible, total = record.get("date"), counts.get("eligible"), counts.get("total")
        stage = "eligible"
    elif source == "weekly_ml_daily_state/ledger.json" and decision and not key.startswith("benchmark_"):
        forecast, _ = read(f"weekly_ml_state/forecasts/{decision}.json")
        record = (forecast or {}).get("universe_snapshot", {})
        day, eligible, total = decision, record.get("live_features"), record.get("configured")
        stage = "features"
    elif source == "tfg_state/ledger.json":
        record = book.get("pending_signal") or {}
        universe, _ = read("data/universe-xnys.json")
        day, eligible, total = record.get("asof"), record.get("universe_count"), (universe or {}).get("count")
        stage = "evaluated"
    elif source in {"capital_cycle_state/ledger.json", "buy_the_dip_state/ledger.json"}:
        signal = (book.get("signals") or [{}])[-1]
        record = signal.get("coverage") or {}
        day, eligible, total = signal.get("date"), record.get("scored"), record.get("frozen_universe")
        stage = "scored"
    else:
        return None
    if date(day) and type(eligible) is int and type(total) is int and 0 <= eligible <= total <= 1000:
        return {"date": day, "eligible": eligible, "total": total, "stage": stage}
    return None


def buy_the_dip_monitor(book, *, read_runtime=read):
    """Compact, source-backed status for the public IL-039 paper campaign.

    Never infer a trading order from a held position, a success from missing
    runtime evidence, or a live quote from a historical NAV.
    """
    if not isinstance(book, dict) or not isinstance(book.get("equity"), list) or not book["equity"]:
        return None
    last = book["equity"][-1]
    asof = date(book.get("last_session"))
    if asof is None or last.get("date") != asof:
        return None
    positions = book.get("positions")
    if not isinstance(positions, dict) or len(positions) > 10 or any(not clean_ticker(t) for t in positions):
        return None
    nav = number(last.get("nav"))
    cash = last.get("cash")
    if nav is None or type(cash) not in (int, float) or not 0 <= cash <= nav:
        return None
    signal = date(book.get("last_signal_session"))
    events = book.get("events") or []
    if not isinstance(events, list):
        return None
    fills = [date(e.get("date")) for e in events if isinstance(e, dict)
             and e.get("type") == "fill" and date(e.get("date"))]
    last_fill = max(fills, default=None)
    pending = book.get("pending")
    if pending is not None and (not isinstance(pending, dict)
        or not isinstance(pending.get("target_weights"), dict)):
        return None
    pending_count = len(pending["target_weights"]) if pending else 0
    if pending_count > 10:
        return None
    runtime, _ = read_runtime("strategy_runtime/buy_the_dip_strategy.json")
    last_run = None
    if isinstance(runtime, dict) and runtime.get("workflow_key") == "buy_the_dip_strategy":
        run_id = runtime.get("run_id")
        if (type(run_id) is int and run_id > 0 and runtime.get("event") == "schedule"
                and runtime.get("outcome") in ("success", "failure", "skipped")
                and isinstance(runtime.get("recorded_at_utc"), str)):
            last_run = {"run_id": run_id, "outcome": runtime["outcome"],
                        "recorded_at_utc": runtime["recorded_at_utc"]}
    replay = runtime.get("verified_replay") if isinstance(runtime, dict) else None
    recovery = None
    if (last_run and last_run["outcome"] == "failure" and isinstance(replay, dict)
            and replay.get("status") == "verified_noop"
            and replay.get("session") == asof
            and replay.get("market_hash") == book.get("market_hashes", {}).get(asof)
            and isinstance(replay.get("market_hash"), str)
            and len(replay["market_hash"]) == 64
            and type(replay.get("run_id")) is int and replay["run_id"] > 0
            and isinstance(replay.get("recorded_at_utc"), str)
            and replay["recorded_at_utc"] > last_run["recorded_at_utc"]):
        recovery = {k: replay[k] for k in ("session", "run_id", "recorded_at_utc", "status")}
    return {"mode": "monthly_signal_daily_mark", "source": "buy_the_dip_state/ledger.json",
            "asof": asof, "nav": round(nav, 2), "cash": round(cash, 2),
            "held_tickers": sorted(positions), "last_signal_session": signal,
            "last_fill_session": last_fill, "pending_count": pending_count,
            "last_run": last_run, "verified_replay": recovery}


def buy_dip_universe(book, *, read_review=read):
    """Read only saved monthly evidence. Older runs have incomplete per-name detail."""
    if not isinstance(book, dict):
        return None
    signal = next((record for record in reversed(book.get("signals") or [])
                   if date(record.get("date"))), None)
    if not signal:
        return None
    asof = date(signal["date"])
    coverage = signal.get("coverage") or {}
    if (coverage.get("frozen_universe") != 503 or
            type(coverage.get("scored")) is not int or
            type(coverage.get("entry_eligible")) is not int):
        return None
    if not 0 <= coverage["entry_eligible"] <= coverage["scored"] <= 503:
        return None
    universe_path = ROOT / "weekly_ml/universe_sp500_2026-09-29.csv"
    if not universe_path.is_file():
        return None
    raw = universe_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != book.get("universe_hash"):
        raise ValueError("Buy The Dip universe changed relative to frozen ledger")
    with universe_path.open(encoding="utf-8", newline="") as stream:
        records = list(csv.DictReader(stream))
    entities = {item.get("symbol"): item for item in records if clean_ticker(item.get("symbol"))}
    if len(entities) != 503 or len(records) != len(entities):
        raise ValueError("Buy The Dip frozen universe must contain 503 unique symbols")
    selected = {r["ticker"]: r for r in signal.get("selected", [])
                if isinstance(r, dict) and clean_ticker(r.get("ticker"))}
    if len(selected) > 10 or not set(selected) <= set(entities):
        raise ValueError("Selected symbols mismatch the frozen universe")

    path = f"buy_the_dip_state/universe_reviews/{asof}.json"
    review, digest = read_review(path)
    if review is not None:
        if (review.get("schema_version") != 1 or review.get("decision_session") != asof
                or review.get("universe_hash") != book.get("universe_hash")
                or review.get("universe_count") != len(entities)
                or review.get("scored_count") != coverage["scored"]
                or review.get("eligible_count") != coverage["entry_eligible"]
                or review.get("selected_count") != len(selected)
                or not isinstance(review.get("rows"), list)
                or len(review["rows"]) != len(entities)):
            raise ValueError("Buy The Dip monthly universe review does not reconcile")
        rows = []
        for item in review["rows"]:
            if not isinstance(item, dict) or item.get("ticker") not in entities:
                raise ValueError("Invalid Buy The Dip review ticker")
            original = entities[item["ticker"]]
            if original["sector"] != item.get("sector"):
                raise ValueError("Changed sector in Buy The Dip review")
            rows.append({**item, "name": original["security"]})
        if len({row["ticker"] for row in rows}) != 503:
            raise ValueError("Duplicate ticker in Buy The Dip review")
        complete = True
    else:
        if (ROOT / path).exists():
            raise ValueError("Present Buy The Dip review is unreadable")
        # Scores of the 338 other scored firms were never stored; do not
        # reconstruct them from today's fundamentals and pretend point-in-time.
        def historical_row(ticker, item):
            return {
                "ticker": ticker, "name": item["security"], "sector": item["sector"],
                "status": "selected" if ticker in selected else "historical_detail_missing",
                "score": number(selected[ticker].get("composite_score")) if ticker in selected else None,
                "valuation": number(selected[ticker].get("valuation_score")) if ticker in selected else None,
                "quality": number(selected[ticker].get("quality_score")) if ticker in selected else None,
                "allocation": number(selected[ticker].get("capital_allocation_score")) if ticker in selected else None,
                "dislocation": number(selected[ticker].get("dislocation_score")) if ticker in selected else None,
                "catalysts": selected[ticker].get("catalyst_votes") if ticker in selected else None,
                "weight": selected[ticker].get("weight") if ticker in selected else None,
                "eligible": None,
                "reasons": [],
            }
        rows = [historical_row(t, item) for t, item in sorted(entities.items())]
        complete = False

    return {
        "schema": "btd_monthly_universe_v1",
        "mode": "complete" if complete else "historical_partial",
        "decision_session": asof,
        "coverage": {
            "universe": 503,
            "price_usable": coverage.get("price_usable"),
            "scored": coverage["scored"],
            "eligible": coverage["entry_eligible"],
            "selected": len(selected),
        },
        "rows": rows,
        "source": "contemporaneous_review" if complete else "archived_selected_only",
    }


def genetic_open_rejections(book, latest):
    """Expose explicit IL-044 minimum-size rejections, including pre-close days.

    Older receipts predate the ticker list. Join their dated native events
    with the original opening receipt without inferring a reason from a gap.
    """
    markers = book.get("forward_executions") or {}
    rejected = defaultdict(set)
    for event in book.get("outage_events", []):
        if (not isinstance(event, dict) or event.get("type") != "unfilled_below_min_notional"
                or event.get("execution") != "forward_observed_paper"):
            continue
        day, ticker = date(event.get("date")), clean_ticker(event.get("ticker"))
        if not day or not latest or day < latest or not ticker:
            continue
        marker = markers.get(f"IL-044:{day}:open:all:genetic_forward_v1")
        if (not isinstance(marker, dict) or marker.get("mode") != "open"
                or marker.get("session") != day or not isinstance(marker.get("fill_tickers"), list)
                or ticker in marker["fill_tickers"] or marker.get("fills_count") != len(marker["fill_tickers"])
                or not marker.get("lock_sha256") or not marker.get("source_commit")
                or not isinstance(marker.get("recorded_at_utc"), str)):
            continue
        rejected[day].add(ticker)
    evidence = []
    for day, tickers in sorted(rejected.items()):
        marker = markers[f"IL-044:{day}:open:all:genetic_forward_v1"]
        if marker.get("below_minimum_tickers", sorted(tickers)) != sorted(tickers):
            continue
        evidence.append({"session": day, "below_minimum_tickers": sorted(tickers),
                         "lock_sha256": marker["lock_sha256"], "source_commit": marker["source_commit"],
                         "recorded_at_utc": marker["recorded_at_utc"]})
    return evidence


def classic_open_incidents(book, latest):
    """Project actual rejected opening orders; do not infer them from missing fills.

    The canonical opening marker establishes the session and recording time,
    including when no fills occurred. A rejection may precede the next NAV mark.
    """
    if not latest or not isinstance(book.get("forward_executions"), dict):
        return []
    markers = {}
    for key, marker in book["forward_executions"].items():
        if not isinstance(marker, dict) or not isinstance(key, str):
            continue
        day = date(marker.get("session"))
        stamp = marker.get("recorded_at_utc")
        if (not day or day < latest or not key.endswith(":" + day + ":open:classic_forward_v1")
                or marker.get("mode") != "forward_observed_paper"
                or not isinstance(marker.get("fill_tickers"), list)
                or not isinstance(stamp, str)):
            continue
        try:
            if datetime.fromisoformat(stamp.replace("Z", "+00:00")).utcoffset() is None:
                continue
        except ValueError:
            continue
        markers[day] = marker
    def cash(value):
        return float(value) if type(value) in (int, float) and 0 <= value < 10**8 else None
    incidents = {}
    for event in book.get("events", []):
        if not isinstance(event, dict):
            continue
        day, ticker, side = date(event.get("date")), clean_ticker(event.get("ticker")), event.get("side")
        marker = markers.get(day)
        if not marker or not ticker or side not in SIDES or ticker in marker["fill_tickers"]:
            continue
        reason = event.get("reason")
        if event.get("type") == "unfilled" and reason in ("insufficient_cash", "below_minimum_notional"):
            if "insufficient_cash" in (event.get("reasons") or []):
                reason = "insufficient_cash"
            required, available = cash(event.get("required_cash")), cash(event.get("available_cash"))
            minimum = cash(event.get("minimum_notional"))
            if reason == "insufficient_cash" and (required is None or available is None or required <= available):
                continue
            if reason == "below_minimum_notional" and (required is None or minimum is None or required >= minimum):
                continue
        elif event.get("type") == "unfilled_missing_open_quote" and reason == "unavailable_observed_quote":
            required = available = minimum = None
        else:
            continue
        incidents[(day, ticker, side)] = {
            "date": day, "ticker": ticker, "side": side, "reason": reason,
            "recorded_at_utc": marker["recorded_at_utc"],
            "required_cash": required, "available_cash": available,
            "minimum_notional": minimum,
        }
    return [incidents[k] for k in sorted(incidents)]


def cash_decisions(book):
    """Read actual ledger diagnostics, including same-day rejections before NAV mark.

    A discarded signal or an unfilled order is never an execution.
    """
    reasons = {"insufficient_cash", "below_minimum_notional",
               "insufficient_cash_preflight", "below_minimum_notional_preflight",
               "no_verified_sale_to_free_slot_preflight"}
    rows = []
    for event in book.get("events", []):
        if (not isinstance(event, dict) or event.get("type") not in ("signal_discarded", "unfilled")
                or event.get("side") != "buy" or event.get("reason") not in reasons
                or not date(event.get("date")) or not clean_ticker(event.get("ticker"))):
            continue
        required, available = event.get("required_cash"), event.get("available_cash")
        if any(type(x) not in (int, float) or not 0 <= x < 10**8 for x in (required, available)):
            continue
        row = {"date": event["date"], "ticker": event["ticker"], "reason": event["reason"],
               "stage": "preflight" if event["type"] == "signal_discarded" else "execution",
               "required_cash": required, "available_cash": available}
        estimate = event.get("estimated_sale_proceeds")
        if type(estimate) in (int, float) and 0 <= estimate < 10**8:
            row["estimated_sale_proceeds"] = estimate
        rows.append(row)
    return rows[-512:]


def live_book(original, book, source, parent, key=None):
    latest = date(original.get("last_session"))
    base = {"label": original["label"], "currency": original.get("currency"),
            "session": latest, "decision_session": None,
            "status": "unavailable", "signals": [], "executions": []}
    if not isinstance(book, dict):
        return base
    history = book.get("equity") or []
    if key in ICHIMOKU_KEYS and not history:
        return base
    latest = (date(history[-1].get("date")) if history else date(book.get("last_session"))) or latest
    signals = pending_signals(book)
    last_signal = book.get("last_signal_session", (parent or {}).get("last_signal_session"))
    decision = max([d for d in [date(last_signal), *(item["decision_session"] for item in signals)] if d],
                   default=None)
    pause = book.get("paused_missing_quotes") or {}
    pause_reason = pause.get("reason") if isinstance(pause, dict) else None
    actions = normalize_ledger(book, source).get(latest, [])
    if source == "AGENTE/genetic_invest_agent/registro_historico/diario_portfolio_forward_2026-10-12.json":
        actions = [{"ticker": trade["ticker"], "side": trade["side"].lower(),
                    "price": number(trade.get("fill")), "signal_date": date(trade.get("signal_date"))}
                   for trade in book.get("trades", []) if trade.get("session") == latest
                   and clean_ticker(trade.get("ticker")) and str(trade.get("side")).lower() in SIDES]
    executions = [{"ticker": item["ticker"], "action": item["side"], "price": item["price"],
                   "decision_session": item["signal_date"],
                   **({"contingency": item["contingency"], "quantity":item["quantity"], "fee":item["fee"]}
                      if "contingency" in item else {})} for item in actions]
    return {**base, "session": latest, "decision_session": decision, "signals": signals,
            **({"monitor": buy_the_dip_monitor(book),
                "universe_review": buy_dip_universe(book)}
               if source == "buy_the_dip_state/ledger.json" else {}),
            "status": "paused" if pause else "recorded",
            "pause_date": date(pause.get("date")) if isinstance(pause, dict) else None,
            "pause_reason": pause_reason if pause_reason in
            ("missing_ohlc", "unreconciled_session", "expired_open") else None,
            "executions": executions,
            **({"cash_decisions": cash_decisions(book)} if source == "classic_sp500_state/ledger.json" else {}),
            **({"order_incidents": classic_open_incidents(book, latest)}
               if source == "classic_sp500_state/ledger.json" else {}),
            **({"genetic_open_rejections": genetic_open_rejections(book, latest)}
               if source == GENETIC_LEDGER else {}),
            "analysis": analysis_trace(book, source, parent, key),
            "analysis_coverage": analysis_coverage(book, source, parent, key or "", decision)}


def build(signal_tracks=None):
    registry,_=read("data/original-track-map.json")
    dashboard,_=read("strategy_state/dashboard.json")
    if not isinstance(registry,dict) or len(registry)!=65 or len(dashboard.get("tracks",[]))!=65:
        raise ValueError("Incomplete strategy registry")
    prices=price_history()
    tracks={}
    for original in dashboard["tracks"]:
        source_id=original["id"]
        slot=registry[source_id]
        filename,key=source_for(source_id)
        doc,digest=read(filename) if filename else (None,None)
        book=source_book(doc,filename,key) if filename else None
        if signal_tracks is not None and (10 <= int(slot[3:]) <= 44 or slot in ("IL-057", "IL-068")):
            signal_tracks[slot] = live_book(original, *signal_book(source_id, book, filename, doc), key=key)
        journal_days=[x["date"] for x in original.get("equity_history",[]) if date(x.get("date"))]
        if not isinstance(book,dict):
            tracks[slot]={"source_id":source_id,"status":"no_executed_actions_documented",
                          "source_path":filename,"source_sha256":digest,"currency":original.get("currency"),
                          "sessions":[{"date":d,"actions":[],
                                       "audit_note":"NAV registrado; no se conserva un detalle verificable de órdenes para esta sesión."}
                                      for d in journal_days],
                          "prices":{},
                          "coverage":{"executions":0,"priced_executions":0,
                                      "unpriced_executions":0,"corporate_conversions":0,
                                      "modelled_week_close_sales":0,
                                      "ledger_actions_excluding_week_close_proxy":0}}
            continue
        actions=normalize_ledger(book,filename)
        mergers=corporate_events(book) if filename=="classic_sp500_state/ledger.json" else []
        if book.get("cash_rights"):
            if str(ROOT) not in sys.path:
                sys.path.insert(0,str(ROOT))
            from market_data import cash_rights
            cash_rights.value(book,datetime.now(timezone.utc).date().isoformat())
            for ticker,right in book["cash_rights"].items():
                lot=right["original_position"]
                qty=lot.get("shares",lot.get("quantity")) if isinstance(lot,dict) else lot
                mergers.append((ticker,None,{**right,"original_position":{"shares":qty},
                                             "fixed_cash_receivable":right["fixed_usd"]}))
        mergers_by_day=defaultdict(list)
        for previous,successor,event in mergers:
            mergers_by_day[event["date"]].append((previous,successor,event))
        days=sorted(set(equity_days(book)) | set(actions.keys()) | set(journal_days)
                    | set(mergers_by_day))
        # Replay *executed* quantity changes (never pending orders or signals).
        # Only classic_sp500/run.py has the documented full-position sell
        # semantics needed to attribute the entire remaining quantity.
        classic=classic_model(filename,key)
        holdings={}
        converted_holdings=set()
        latest=max(days) if days else None
        positions=book.get("positions",{}) if isinstance(book.get("positions"),dict) else {}
        split_events=defaultdict(list)
        if classic:
            for e in book.get("events",[]):
                if isinstance(e,dict) and e.get("type")=="split" and date(e.get("date")):
                    split_events[e["date"]].append(e)
        session_rows=[]
        ever=set()
        for day in days:
            for split in split_events.get(day,[]):
                ticker=clean_ticker(split.get("ticker"))
                ratio=number(split.get("ratio"))
                if ticker in holdings and ratio:
                    holdings[ticker]*=ratio
            events=list(actions.get(day,[]))
            traded={x["ticker"] for x in events}
            for item in events:
                ticker=item["ticker"]
                if item["side"]=="buy":
                    if classic and item["reason_basis"]=="not_recorded":
                        item["reason"]=explain_classic_buy(classic,item)
                        item["reason_basis"]="engine_rule"
                        item["rule_source"]="classic_sp500/run.py"
                    qty=item.get("quantity")
                    if qty is not None:
                        holdings[ticker]=holdings.get(ticker,0)+qty
                    else:
                        holdings.pop(ticker,None)
                elif item["side"]=="sell":
                    if classic and item.get("quantity") is None and ticker in holdings:
                        # The classic engine always liquidates entire positions.
                        item["quantity"]=holdings[ticker]
                    qty=item.get("quantity")
                    held=holdings.get(ticker)
                    if held is not None and qty is not None and held-qty>1e-7:
                        holdings[ticker]=held-qty
                    else:
                        holdings.pop(ticker,None)
                        converted_holdings.discard(ticker)
                ever.add(ticker)
            for previous,successor,event in mergers_by_day.get(day,[]):
                original_position=event["original_position"]
                expected=number(original_position.get("shares"))
                held=holdings.get(previous)
                # Never pretend a corporate conversion is a market sale.
                if held is None or expected is None or abs(held-expected)>max(.00001,expected*.000001):
                    raise ValueError("Corporate predecessor quantity cannot be reconciled: "+previous)
                holdings.pop(previous)
                converted_holdings.discard(previous)
                successors=number(event.get("successor_whole_shares"))
                if successor is not None:
                    if successors is None:
                        raise ValueError("Missing corporate successor shares")
                    holdings[successor]=holdings.get(successor,0)+successors
                    if successors>0:converted_holdings.add(successor)
                    ever.add(successor)
                elif successors is not None:
                    raise ValueError("Cash conversion cannot create successor shares")
                ever.add(previous)
                traded.add(previous)
                fixed_receivable=event.get("fixed_cash_receivable")
                try:cash=float(fixed_receivable)
                except (ValueError,TypeError):raise ValueError("Invalid corporate receivable")
                if not 0<=cash<10**8:raise ValueError("Nonpositive corporate receivable")
                recorded_at=event.get("recorded_at_utc")
                if not isinstance(recorded_at,str) or not recorded_at.endswith("+00:00"):
                    raise ValueError("Corporate event timestamp not verified")
                description = (previous+" → "+successor+"; "+str(int(successors))+" acciones sucesoras enteras y "
                               if successor else previous+" → efectivo; ")
                events.append({
                    "ticker":previous,"side":"corporate_action","price":None,
                    "quantity":expected,"price_basis":"not_applicable",
                    "reason":("Conversión corporativa registrada: "+description+
                              ("%.2f" % cash)+" USD de derecho de cobro pendiente. "+
                              "No es una venta ni una compra ejecutada. Registro: "+recorded_at+"."),
                    "reason_basis":"recorded","evidence":filename,"signal_date":None,
                    "successor_ticker":successor,"successor_quantity":successors,
                    "receivable_cash":cash,"recorded_at_utc":recorded_at,
                    "action_id":event.get("action_id")
                })
            for ticker in sorted(holdings.keys()-traded):
                price_point=next((p for p in prices.get(ticker,[]) if p["date"]==day),None)
                current_pos=positions.get(ticker)
                # The final positions file only proves the entry price for the
                # currently held lot, not for an earlier closed/reopened lot.
                same_lot=isinstance(current_pos,dict) and date(current_pos.get("entry_date")) and current_pos["entry_date"]<=day
                qty=holdings[ticker] if holdings[ticker]>0 else None
                record={"ticker":ticker,"side":"hold","price":None,
                        "quantity":qty,
                        "reason":"Posición abierta sin orden de venta registrada; continuidad contable inferida.",
                        "reason_basis":"inferred_position_continuity",
                        "evidence":filename,"signal_date":None}
                if same_lot:
                    record["entry_price"]=number(current_pos.get("entry_price"))
                    record["entry_date"]=current_pos["entry_date"]
                if price_point is not None and original.get("currency")=="USD":
                    record["reference_close"]=price_point["price"]
                    record["reference_sha256"]=price_point["snapshot_sha256"]
                if classic:
                    record["reason"]=explain_classic_hold(classic,ticker,day,current_pos if same_lot else None,
                                                          price_point,day==latest,converted=ticker in converted_holdings)
                    record["rule_source"]="classic_sp500/run.py"
                events.append(record)
            if day in journal_days or day in actions or day in mergers_by_day:
                session_rows.append({"date":day,"actions":events,
                                     "audit_note":None if events else
                                     "Sin operaciones ni posiciones reconstruibles del libro en esta sesión."})
        # A source with no event history is NOT transformed into a fictional cash strategy.
        if not actions and not (book.get("trades") or []):
            status="nav_only_or_no_actions"
        else:status="partial_executions_documented"
        by_symbol={}
        for ticker in sorted(ever):
            by_symbol[ticker]=prices.get(ticker,[]) if original.get("currency")=="USD" else []
        executed=[a for row in session_rows for a in row["actions"] if a["side"] in ("buy","sell")]
        conversions=[a for row in session_rows for a in row["actions"] if a["side"]=="corporate_action"]
        # This legacy aggregate counts ledger buy/sell ACTIONS, including the
        # Friday weekly-ML OHLC modelled exits. Disclose that subset explicitly
        # so the public dashboard never calls them observed paper executions.
        modelled = sum(a.get("price_basis") == "historical_week_close_proxy"
                       for a in executed)
        coverage={"executions":len(executed),
                  "priced_executions":sum(number(a.get("price")) is not None for a in executed),
                  "unpriced_executions":sum(number(a.get("price")) is None for a in executed),
                  "modelled_week_close_sales":modelled,
                  "ledger_actions_excluding_week_close_proxy":len(executed)-modelled,
                  "modelled_exit_sales":sum(a.get("price_basis") in MODELLED_EXIT_BASES for a in executed),
                  "corporate_conversions":len(conversions)}
        # Preserve split events as adjustments, not as simulated orders.
        split_adjustments = [
            {"date":item["date"],"ticker":item["ticker"],"ratio":float(item["ratio"])}
            for item in book.get("events",[]) if isinstance(item,dict)
            and item.get("type")=="split" and date(item.get("date"))
            and clean_ticker(item.get("ticker")) and number(item.get("ratio"))
        ]
        tracks[slot]={"source_id":source_id,"status":status,
                      "source_path":filename,"source_sha256":digest,"currency":original.get("currency"),
                      "sessions":session_rows,"prices":by_symbol,"splits":split_adjustments,
                      "coverage":coverage}
    return {"schema":"midas_operations_audit_v1","purpose":"read_only_paper_decision_evidence",
            "asof":max((x.get("last_session") or "" for x in dashboard["tracks"]),default=""),
            "notes":["Solo constan las operaciones disponibles en libros versionados.",
                     "MANTENER es continuidad contable inferida, no una señal explícita.",
                     "Los cierres bursátiles publicados cubren únicamente las sesiones con snapshots locales; no se interpolan precios intermedios.",
                     "No se atribuyen retornos adicionales ni se generan órdenes."],
            "tracks":tracks}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--signals-output", type=Path)
    parser.add_argument("--opening-plans", action="store_true")
    args=parser.parse_args()
    signal_tracks = {} if args.signals_output else None
    doc=build(signal_tracks)
    if args.signals_output:
        assert len(signal_tracks) == 37 and {"IL-057", "IL-068"} <= signal_tracks.keys()
        args.signals_output.parent.mkdir(parents=True, exist_ok=True)
        now = datetime.now(timezone.utc)
        extra = {}
        if args.opening_plans:
            from build_opening_plan import opening_plans
            extra["opening_plans"] = opening_plans(now)
        args.signals_output.write_text(json.dumps({
            "schema": "midas_execution_signals_v1", "tracks": signal_tracks,
            "published_at_utc": now.isoformat(), **extra,
        }, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n", encoding="utf8")
    assert len(doc["tracks"])==65
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(doc,ensure_ascii=False,separators=(",",":"),sort_keys=True)+"\n",encoding="utf8")
    print("Auditable paper tracks:",len(doc["tracks"]),
          "executed-book tracks:",sum(t["status"]=="partial_executions_documented" for t in doc["tracks"].values()),
          "rows:",sum(len(t["sessions"]) for t in doc["tracks"].values()),
          "executions:",sum(t["coverage"]["executions"] for t in doc["tracks"].values()),
          "priced executions:",sum(t["coverage"]["priced_executions"] for t in doc["tracks"].values()),
          "unpriced dated executions:",sum(t["coverage"]["unpriced_executions"] for t in doc["tracks"].values()),
          "corporate conversions:",sum(t["coverage"]["corporate_conversions"] for t in doc["tracks"].values()))
if __name__=="__main__":main()
