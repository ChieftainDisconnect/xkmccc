---
title: NautilusTrader — how to use it well, and what to expect
status: EVALUATION (not adopted as a platform)
date: 2026-08-20T21:30-03:00
version_tested: nautilus_trader 1.231.0 on Python 3.12.10, Windows x86_64
license: LGPL-3.0-only (copyleft — see §5)
---

# NautilusTrader — usage analysis

Everything below was **verified against the installed package**, not read off a
README. Where something is unverified it says so.

---

## 1. What it actually is

An event-driven trading platform: **Rust core, Python control plane** (PyO3 bindings),
26.7k stars, 20,729 commits, bi-weekly releases. Its value proposition is
**research-to-live parity** — the same matching and execution components run in the
backtest and in production, so a strategy does not silently change behaviour when it
is deployed.

Verified surface:

| Component | What's in it |
|---|---|
| `backtest.engine.BacktestEngine` | `add_venue`, `add_instrument`, `add_data`, `add_strategy`, `run`, `get_result`, `change_fill_model` |
| `backtest.models` | `FillModel`, `LatencyModel`, `FeeModel`, `FixedFeeModel`, `CompetitionAwareFillModel`, `LimitOrderPartialFillModel`, `BestPriceFillModel` |
| `model.data` | `OrderBookDelta`, `OrderBookDeltas`, `OrderBookDepth10`, `QuoteTick`, `TradeTick`, `Bar` |
| `adapters.polymarket` | `PolymarketDataClientConfig`, venue constants, precision limits |

---

## 2. The one thing that decides whether this helps or hurts

**This is the whole analysis in one section. The rest is detail.**

Our most expensive failure was **not a bad signal**. The scalper's −30% stop realized
at a median **−76%** because exits priced off 1-minute klines on a 30-second poll
while the asset collapsed inside a single candle. That is an *execution-model*
fiction — K9 in our kill filter.

NautilusTrader can **either fix that or faithfully reproduce it**, depending entirely
on how it is fed. Verified signatures:

```
FillModel(prob_fill_on_limit=1.0, prob_slippage=0.0, random_seed=None)
```

Read that carefully. `prob_slippage` is **the probability of the fill price slipping
by exactly one tick**. It is a *coin flip*, not a walk down the book. `FillModel`
alone does **not** know how deep your order is, how thin the book is, or what your
exit size does to the price.

So:

| How you feed it | What you get |
|---|---|
| `Bar` data + `FillModel(prob_slippage=…)` | A probabilistic guess dressed as rigour. **This is our scalper's failure mode with more ceremony.** |
| `OrderBookDepth10` / `OrderBookDeltas` + venue `book_type` set to L2 | Orders match against **actual resting liquidity at actual sizes**. This is what satisfies K9.3. |

**The tool does not save you. The configuration does.** Anyone who installs this,
feeds it OHLC bars, sets a slippage probability and reports a Sharpe ratio has
bought sophistication-flavoured self-deception. That is the single most likely way
this goes wrong for us, because it is the *easy* path.

`LatencyModel` is the other half, and it is genuinely good:

```
LatencyModel(base_latency_nanos=1_000_000, insert_latency_nanos=0,
             update_latency_nanos=0, cancel_latency_nanos=0)
```

Nanosecond-resolution simulation of order I/O delay — decision-to-landing latency,
which is K9.4. **Set it from measured numbers, never defaults.** H9 exists precisely
because we measured `slot_delta` instead of assuming it.

---

## 3. How we would actually use it — three uses, ranked

### Use 1 — Replay our own collected order books (VERIFIED VIABLE, highest value)

Our collector writes L2 snapshots. Those map **1:1** onto `OrderBookDepth10`:

```
OrderBookDepth10(instrument_id, bids, asks, bid_counts, ask_counts,
                 flags, sequence, ts_event, ts_init)
```

Verified live: a real Polymarket book converted cleanly, best bid `0.041 x 5654.55`,
best ask `0.042 x 10872.78`. **The replay path works.**

Two constraints found by doing it, not by reading:
- **Exactly 10 levels per side are required** — short books must be padded.
- The CLOB returns **both sides best-LAST**, so levels must be reversed before
  loading. Getting this backwards inverts every fill. (I made exactly this mistake in
  our own collector; it is not hypothetical.)

Why this matters: it converts our 450,000 archived observations from "rows we
computed an edge on" into "a market a simulated order can actually trade against."

### Use 2 — The §9 paper-execution stage

The PM pre-registration already specifies that a PASS buys *"a paper-execution stage
with the real API, still at $0 — measuring whether an order would actually have
filled."* That is this tool's exact purpose. When something passes a gate, use it
here rather than hand-rolling K9 a second time.

### Use 3 — Credential-free live L2 deltas from Polymarket

`adapters.polymarket` streams **L2_MBP order-book deltas**, and the public v2 data
client **requires no credentials**, so it stays $0. Strictly better than our 120 s
REST polling for measuring how long a state persists.

**Hard limitation:** its historical loader returns **trades, not historical order
books** (10,000-offset pagination cap). It **cannot retro-test coherence**. Forward
collection stays mandatory — this does not unlock the past.

---

## 4. What to expect — calibrated

**What it will do:**
- Make an execution model honest *if* fed book data. This is real and it is the reason
  to care.
- Remove the research→live rewrite step, and the divergence that comes with it.
- Give nanosecond time resolution and deterministic, reproducible runs.

**What it will NOT do — and expecting otherwise is the trap:**
- **It will not find an edge.** It is an instrument, not a source of alpha. We have
  six falsified hypothesis classes; a better simulator does not make a seventh appear.
- **It will not make a bad strategy good.** Applied to no edge, it produces a
  high-fidelity picture of losing money.
- **It will not protect against overfitting.** K7 still binds in full: multiplicity,
  deflated Sharpe, the ≥3.0 t-stat bar, walk-forward discipline. Nautilus will happily
  backtest the 200th variant you tried and report it beautifully. **A good-looking
  Nautilus backtest is not evidence.** It raises execution fidelity, and raises nothing
  else.
- **It will not fix survivorship or look-ahead bias in the data you feed it** (K8).

**Effort:** this is a real platform, not a library. Expect **days** to a first
trustworthy backtest — venue config, instrument definitions, account setup, data
conversion — not an afternoon. Budget that honestly or don't start.

---

## 5. Costs and traps

| Trap | Detail |
|---|---|
| **LGPL-3.0 copyleft** | Fine for internal research. Matters the moment anything is distributed. Decide before, not after. |
| **Bar-based backtesting** | Available and easy, and it reproduces our exact historical failure. If bars are used, say so loudly in the result. |
| **Default latency** | `base_latency_nanos` defaults to 1 ms. A default is an assumption. Measure ours. |
| **`FillModel` misread as depth-aware** | It is probabilistic one-tick slippage. Depth realism comes from L2 data, not from this class. |
| **No historical books on Polymarket** | Trades only, 10k-offset cap. Cannot retro-test coherence. |
| **Dependency weight** | Pulls pandas 3.x, pyarrow 25, numpy 2.4. Installed cleanly here, but it is not a small footprint. |

---

## 6. Recommendation

**Do not adopt as a platform now** — we have no hypothesis that passes a gate, and
infrastructure before hypothesis is the inversion G1–G8 exists to prevent.

**Do keep it installed**, and use it for exactly two things when the moment arrives:
1. Replaying our archived and future order-book data through a real matching engine
   (viable today, verified above).
2. The §9 paper-execution stage for anything that ever passes.

The honest summary: **it is the right answer to the question that actually cost us
money, and no answer at all to the question of whether there is money to be made.**
Those are different questions, and only the second one is currently open.


---

📡 daily picks: [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
