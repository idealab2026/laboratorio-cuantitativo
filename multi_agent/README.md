# MIDAS Debate Alpha · zero-cost experimental strategy

**Scientific status: IMPLEMENTED CODE / NO VERIFIED FORWARD RETURNS YET.**

Independent institutional reimplementation inspired by the *roles* of
[TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents)
(Apache-2.0 project). No vendor code, prompts, decision memory or histories
were copied. This is **NOT the TradingAgents LLM**, and it makes **zero**
LLM calls. Do not describe its rule-based specialists as AI model inference.

## Committee and causal signal

- **Technical specialist:** five observed session intervals of price momentum.
- **Relative-strength specialist:** performance minus same-window SPY.
- **Risk specialist:** realized volatility and risk veto.
- **Bull / bear debate:** fixed counterarguments, market-wide risk check.
- **Fundamental and sentiment roles:** explicit ABSTAIN. Verified point-in-time
  financial statements and news archives are unavailable; no invented evidence.
- **Portfolio manager:** up to 5 long-only US equities, max 18% initial
  capital per name, up to 90% total gross, the balance in paper USD cash.

These transparent roles are deterministic **heuristics**, not trained neural
networks or generative agents. Their thresholds are frozen in
`multi_agent/run.py` and hashed in the output state; they are **research
hypotheses**, not an assertion of an optimal trading model.

Data: existing validated common XNYS daily RAW OHLC observations from the
institutional frozen 503-name universe plus SPY. Six chronologically ordered
snapshots form a five-interval signal. Signals are emitted **after** a
Friday close; full-position sell/reconstitution is queued at the **next
eligible market session's opening**, never on the signal day's close.
Execution assumptions: 0.10% commission **and** 0.05% adverse slippage per
side. State includes SHA-256 checksum, source digests, decisions, observed paper opening fills, cash, holdings, dividends, splits and NAV. The shared market clock requires a sealed prior decision and fresh observations for every held or target security. Without these, no paper trade is recorded. Daily prices provide closing marks only. No broker
connection, margin, borrow, option, capital real or discretionary rewrite.

## Zero-cost and access controls

- Python standard library for the signal and book.
- Reuses the **already installed** market-data pipeline. No extra data
  vendor, API subscription, LangGraph, paid inference, OpenAI token or cloud
  model. GitHub Actions public-repo standard runner is used, subject to
  GitHub account and platform limits; *no guarantee of permanently free usage*.
- Automatic financial use remains **gated by**
  `vars.MIDAS_YAHOO_RIGHTS_CONFIRMED == 'true'`. A public snapshot's
  presence **is not proof of public redistribution rights**. The source
  gate is inherited from the institution's public-market workflow; do not
  bypass it to claim that the strategy is trading.
- A schedule is only an intention. Production requires observed natural
  Action run, exact snapshot date, ledger commit, next-session fill and
  dashboard reconciliation. A green unit test or deployment is not proof.
- Run identity: `idealab2026/laboratorio-cuantitativo`, not any personal
  financial account. Never read or import private portfolios or private
  histories; no automatic mirror of the private MIDAS repository.

## Reproduce offline checks

```bash
python -m unittest discover -s multi_agent/tests -v
python multi_agent/run.py --check
```

The `--daily` entry point is reserved for the guarded main-branch workflow.
It consumes only the **most recently eligible complete XNYS session** and
reuses the existing state if the close is already recorded. Missing sessions with verified prices can be recovered as close-only marks, without retroactive decisions or fills. A missed opening expires and the next eligible weekly close can issue a fresh decision.

## Public competition integration gate

`data/strategy-candidates.json` registers this research identity separately;
the 64 existing identities remain unchanged. At the owner's request the paper
leaderboard may show this strategy as a **provisional, non-comparable** entrant
without claiming that a cash decision is a trade. A source-checked decision
issued before the next market opening is shown as pending, with no return. A
forward curve can start only after an actually recorded, timely non-recovered
close in the cash state selected by that decision. Previous cash marks remain
in the journal but never become competition performance. Later purchases and
sales still require observed opening receipts, source and action controls.

This participation does not certify performance, statistical validity or
comparability. A comparable roster slot continues to require observed forward
fills, non-synthetic source and corporate-action reconciliation, risk controls,
same-session benchmarks and a sufficiently long forward record. Historical
returns and trades are never backfilled.

## Next scientific experiment

`python -m multi_agent.diagnose` replays the most recent recorded decision using
six consecutive XNYS source views that were available by its real issue time.
It checks the last close source identity and requires the production committee
to reproduce the recorded outcome, then reports individual vote and market-veto
ablations. These are exploratory counterfactual selections, not trades, profits,
an out-of-sample test, or a recommendation to change the frozen strategy. Older decisions did not bind every lookback view hash; a matching replay alone
cannot prove their exact historical inputs. Future decisions record the six source
view hashes and availability times, and the diagnostic rejects mismatches.

Compare this deterministic committee against a single comparable momentum
rule under the **same** universe, sessions, signal time, costs and NAV
accounting. Test its vote ablations and OOS regimes without optimizing on
future data. A true LLM committee (e.g. Ollama locally or a verified free
hosted quota) would be a separately named, explicitly consented variant;
it cannot be represented by this deterministic baseline.

The public report is a derived, bounded view of the paper ledger. It distinguishes
recovered close-only marks from observed fills. Provisional ranking starts only
from the first valid forward close and never creates a fill from a cash decision.

The published paper summary also calculates an SPY reference on the same
recorded sessions and checks each source digest against the ledger. It starts
at the first close, holds distributions as cash, excludes dealing costs and
is a mathematical reference, not a fill or a certification of comparability.
If any required source or corporate-action review fails, the reference is
unavailable. Intraday observed fills reconcile to the prior close and do not
manufacture a new NAV before the next verified close.
