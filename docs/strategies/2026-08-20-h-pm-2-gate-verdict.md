---
title: H-PM-2 gate verdict — DEAD
status: FINAL
date: 2026-08-20T19:50-03:00
hypothesis: H-PM-2 (Polymarket binary complement coherence violation)
prereg: docs/strategies/2026-08-12-prediction-market-gate-prereg.md
cost: $0 (read-only public endpoints, no account, no capital)
---

# H-PM-2 — DEAD

**The pre-registered kill criterion was met on an adequate sample. No capital was
ever deployed. Cost of this falsification: $0.**

## The frozen criterion

From §6 of the pre-registration, written before any data was collected:

> **Kill criterion.** Zero violations at `S = $50` net of `F_real`; or median
> persistence < 1s.

## The result

| Measure | Value |
|---|---|
| Observations | **450,000** |
| Distinct markets | 250, across 9 fee strata |
| Wall-clock span | 9.98 h |
| **Coverage** | **2,495 market-hours = 124.8% of §8's ≥2,000 requirement** |
| Fully-filled observations at S=$50 | 135,810 |
| **Violations at S=$50** | **0** |
| Violations at any notional | **0** |
| **Global maximum edge, all 399,065 fully-filled observations** | **exactly −0.001000** |

## The finding, stated plainly

Across 399,065 fully-filled observations, **2,531 sat exactly one tick from a
free lunch and not one ever went past it.** The global maximum edge is exactly
−0.001000 — precisely one `minimum_tick_size`. Not approximately: exactly, in
every stratum, at every notional, in both directions.

**The order book never quoted through the tick.**

## Why the fee-free stratum makes this conclusive

The verdict does not rest on our cost model being right. Where `feeRate == 0`
(API-confirmed via `base_fee == 0`, not string-matched) the bound reduces to
`Σ price` versus `1.0` with **no cost term whatsoever**:

| fee-free stratum | value |
|---|---|
| observations | 45,000 |
| fully-filled buy_all | 22,379 — max edge −0.00100, **0 crossings** |
| fully-filled sell_all | 21,177 — max edge −0.00100, **0 crossings** |

Even with **zero fees**, the book does not cross. This is not a cost verdict.
It is a coherence verdict: **the inefficiency is not there to capture.**

That distinction is the one §4 was built to force, by explicit analogy to the
pump.fun result (−14.5% *at zero fees* — a no-edge problem, not a cost problem).
H-PM-2 lands in the same category, and for the same reason.

## Mechanism of death: the tick floor, not the fee

Addendum 4 found `F < tick_size` at lopsided prices, which meant fees were never
the binding constraint. This run confirms what is: a violation would require
someone to quote **through** the minimum price increment, and across 2,495
market-hours that never happened once.

The market is policed to the finest increment its own rules permit. There is no
room left between "coherent" and "expressible".

## Relationship to the prior art

arXiv:2508.03474 reported **$40M** of realized arbitrage profit from exactly these
two arbitrage types on Polymarket — under a **zero-taker-fee** regime. Our result
is consistent with that, not contradictory: the opportunity was real, it was
harvested, and what remains has been compressed to the tick floor. Addendum 1
recorded the prediction that this raised the prior on R4 failing. It did.

## What is NOT concluded

- **H-PM-1 (multi-outcome coherence) is UNTESTED.** The collector scores binary
  complements only; neg-risk event grouping was never implemented. Its ≥500
  event-hour requirement stands at **0%** coverage. H-PM-1 is neither alive nor
  dead — it was not measured.
- **H-PM-3 (cross-venue)** remains BLOCKED on the Brazil/Kalshi jurisdiction check.
- **H-PM-5 (favourite-longshot fade)** remains CANDIDATE, blocked on the post-fee
  taker figure and the same jurisdiction check.
- R4 persistence was never measurable for H-PM-2, because **there were no
  violations to time.** That is a stronger result than a short persistence
  distribution would have been.

## Standing conclusion

This is the sixth falsified hypothesis class, and the third falsified at $0 before
any capital moved (Kronos, H-INTENT-1, H-PM-2). The project's CONCLUSION holds,
now tested from one further direction: a **model-free arithmetic** bound requiring
no price forecast at all still found nothing capturable.

**Do not reopen H-PM-2.** A faster poll, a bigger universe, or a different
notional is not a new mechanism — the ceiling is the venue's tick size, which no
amount of engineering on our side moves.

## Artifacts

- Collector: `scripts/pm_gate/collect.py` — read-only, $0
- Analysis: `scripts/pm_gate/analyze.py`
- Data: `data/pm_gate/window2.jsonl` (450,000 rows, gitignored)
- Pre-registration + 6 addenda: `docs/strategies/2026-08-12-prediction-market-gate-prereg.md`
