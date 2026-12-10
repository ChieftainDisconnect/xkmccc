> 🚀 **free trading signals — daily picks** — [start here](https://194-242-56-10.sslip.io/m/gh)

# Falsification Log

**A year spent testing crypto trading hypotheses until they broke — six classes tested, six falsified, and three killed for $0 before any capital moved.**

Most public crypto research makes the case that something works. This does the opposite: it records ideas that looked plausible, were measured against pre-registered criteria, and failed — including the measurements that killed them and the mechanism of failure in each case.

---

## What this repository is for

This repository is the evidence trail for a single claim: **a trading idea can be killed cheaply and honestly, before it costs money.**

It serves as a working demonstration of research discipline — pre-registration, power analysis, execution-model realism, adversarial self-verification, and honest loss accounting — applied to a domain that rewards none of those things and punishes their absence. The methodology is the deliverable. There is no edge here, and the documents say so repeatedly and in detail.

Three audiences will find something usable:

- **Engineers and researchers** evaluating whether a strategy, signal service, or backtest is real — the [kill filter](docs/strategies/2026-08-12-hypothesis-kill-filter.md) is a 12-test instrument with concrete FAIL thresholds and a five-minute discard checklist.
- **Anyone studying meme coin market structure** — the [knowledge base](docs/research/memecoin-knowledge/README.md) measures what the space usually asserts, with an N and a method attached to every number.
- **People who have lost money to a trading bot** — the [scalper post-mortem](docs/research/2026-07-25-scalper-postmortem.md) is a full ledger-level account of losing $24.85 and, more usefully, of *why*.

---

## The core results

**Explosions are real and uncapturable.** 39% of signalled tokens touch 2× at some point. The median peak is **1.31×**; the median run-up lasts about **4 minutes**; 90% give back more than half the peak; and **81% end below entry** — against a round-trip cost measured at ~30% of position at realistic size. The opportunity exists, but it sits inside the cost floor.

**The market is policed to the tick.** A prediction-market arbitrage hypothesis went from frozen pre-registration through **450,000 order-book observations (2,495 market-hours)** to a DEAD verdict: zero violations, and the global maximum edge landed at *exactly* one minimum price increment — the book never quotes through the tick. Even in the fee-free stratum, where the bound has no cost term at all, there were **zero** crossings.

**Supply is industrial.** Only **660 of 16,249** pump.fun deployers have ever produced a single token that graduated. At the moment of graduation, bundlers hold **95% of supply (median)**, and median market cap *falls* across that event — graduation is the distribution, not the beginning.

**The most expensive bug was not the signal.** A live bot's −30% stop realized at a median **−76%** because its exits were priced off 1-minute candles on a 30-second poll while the asset collapsed inside one candle. That is an execution-model failure, and it was measurable in advance.

---

## Start here

| Document | What it is |
|---|---|
| [Kill filter](docs/strategies/2026-08-12-hypothesis-kill-filter.md) | 12 tests with FAIL thresholds + an 8-gate discard checklist, grounded in cited base rates |
| [Scalper post-mortem](docs/research/2026-07-25-scalper-postmortem.md) | Real money, 66 trades, ledger-level reconciliation of what actually went wrong |
| [H-PM-2 verdict](docs/strategies/2026-08-20-h-pm-2-gate-verdict.md) | A complete pre-registered falsification, hypothesis → 450k observations → DEAD |
| [Meme coin knowledge base](docs/research/memecoin-knowledge/README.md) | 21 sections of measured market structure, corroborated by two independent datasets |
| [Hypotheses list](docs/strategies/2026-08-12-hypotheses-list.md) | ~22 candidate mechanisms surveyed; exactly one reached a $0 gate |

Other verdicts: [Kronos ML gate](docs/strategies/2026-05-17-kronos-gate-verdict.md) ·
[H9 latency gate](docs/strategies/2026-06-01-h9-m0-latency-verdict.md) ·
[CoW solver gate](docs/strategies/2026-07-01-cow-solver-gate-verdict.md)

Pre-registrations (written *before* the data was read):
[prediction-market gate](docs/strategies/2026-08-12-prediction-market-gate-prereg.md) ·
[meme coin forward experiment](docs/strategies/2026-08-21-memecoin-forward-prereg.md)

---

## The tooling

All read-only, all $0, no account or capital required.

```
scripts/pm_gate/collect.py         L2 order-book collector (Polymarket), heartbeat progress
scripts/pm_gate/collect_events.py  multi-outcome (neg-risk) basket collector
scripts/pm_gate/analyze.py         coverage, edge distribution, persistence derivation
scripts/pm_gate/replay.py          order-book replay cross-validated against NautilusTrader
scripts/memecoin/forward_collect.py  survivorship-free birth-to-outcome collector
```

`replay.py` is worth a look on its own: it validates a hand-rolled order-book sweep against
NautilusTrader's real matching engine (30/30 exact), and was then **deliberately broken to
prove the check can fail** — a cross-check that always passes is worthless. See the
[platform analysis](docs/infra-notes/2026-08-20-nautilus-trader-usage-analysis.md).

---

## How to read the corrections

Several documents correct themselves in place rather than quietly overwriting. A
25×-looking feature collapsed to a −0.151 correlation once cohort-selection circularity was
removed; a pilot's headline numbers were superseded by a 4.7×-larger sample that was
*worse*; two machine-generated research claims dissolved on primary-source checks. Those
corrections are left visible on purpose — they are the point, not embarrassments to hide.

## Scope

This is a **curated extract** from a larger private working repository. Some documents
reference files kept outside this publication (earlier exploratory research, personal
holdings analysis, execution machinery for the falsified hypotheses). Cross-references to
paths not present here are expected.

**Nothing in this repository is financial advice, and none of it describes a profitable
strategy.** It documents the opposite, deliberately.


---

**📡 free trading signals — daily picks** → https://194-242-56-10.sslip.io/m/gh
