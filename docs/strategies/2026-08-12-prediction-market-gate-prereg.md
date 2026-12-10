---
title: Pre-registration — H-PM (prediction-market coherence gate)
status: FROZEN
frozen_at: 2026-08-12T22:10-03:00
author: operator + engine
supersedes: none
falsified_prior: H9, Kronos, H-INTENT-1, H-TRENCH-EARLY, H-SCALPER-LIVE
origin: Conway/automaton evaluation 2026-08-12 — "prediction-market arbitrage" was the
        only named revenue mechanism in that project not already covered by our
        falsification record. The repo itself was rejected (see §0).
---

# Pre-registration — H-PM: prediction-market coherence gate

> **Frozen document.** Hypotheses, thresholds, decision rules and kill criteria below are
> fixed as of the commit that adds this file. Changes are made ONLY as dated addenda at
> the bottom — never by editing frozen sections. The point of freezing is to define
> "success" *before* seeing the outcomes.

> **This is a falsification framework, not a profit forecast.** The prior is that this
> dies like the five before it. A PASS is a statistical result, not an instruction to
> deploy capital (§9).

---

## 0. Why this hypothesis exists at all

On 2026-08-12 we evaluated `Conway-Research/automaton` for adoption and **rejected it**
(no revenue mechanism; the author states in his own issue #192 that each agent must
"invent its own revenue stream from scratch"; of 34,556 on-chain-registered agents only
105 — 0.30% — can accept payment at all, with no published net-positive P&L anywhere).

Of the revenue strategies that project *names*, exactly one is a falsifiable mechanism
rather than a human-market execution task: **prediction-market arbitrage**. It is also
the only one that is **not** a member of any class we have already killed:

| Dead class | Why H-PM is not it |
|---|---|
| H9 — Solana atomic cross-DEX arb | Not a sub-slot latency race; the claim here is that violations *persist* for seconds+. That persistence is itself the falsifiable quantity. |
| Kronos — ML price prediction | H-PM makes **no price forecast at all**. It tests accounting identities. |
| H-INTENT-1 — CoW solver | Different venue, different mechanism; no batch-auction surplus involved. |
| H-TRENCH-EARLY / H-SCALPER-LIVE | Not memecoins, not bonding curves, no directional entry. |
| KOL copy-trading | No signal being copied. |

**The load-bearing distinction:** every hypothesis we have falsified required us to be
*right about a future price*. H-PM-1 and H-PM-2 do not. They test whether a set of
simultaneously-quoted prices violates a **hard arithmetic bound** by more than the cost
of trading. Either the books violate it or they do not — there is no model to overfit.

That property is what makes this worth a $0 gate. It is not evidence that it will pass.

---

## 1. The mechanism, stated plainly

On Polymarket, a market's outcome tokens live in a **Conditional Token Framework (CTF)**
vault with two permissionless, always-available operations:

1. **Split** — deposit 1 USDC, receive 1 YES + 1 NO.
2. **Merge / redeem** — surrender 1 YES + 1 NO, receive 1 USDC.

Those two operations pin the pair's combined value to exactly 1 USDC, *by construction*,
regardless of what anyone believes about the event. Nothing enforces that the order book
respects the pin except someone showing up to take the free money.

That gives two model-free arbitrage bounds. Let `F` be the all-in round-trip cost floor
(§4), expressed in USDC per 1-unit pair:

- **Underpricing bound.** If `ask(YES) + ask(NO) < 1 − F` → buy both legs, redeem the
  pair for 1 USDC. Profit is locked at execution; the event outcome is irrelevant.
- **Overpricing bound.** If `bid(YES) + bid(NO) > 1 + F` → split 1 USDC into the pair,
  sell both legs into the bids. Again locked at execution.

The same identity generalises to mutually-exclusive, exhaustive multi-outcome events
(N candidates, exactly one wins): `Σ ask(outcome_i) < 1 − F` is the same free lunch
across N legs. **This is the more promising case**, because on Polymarket a multi-outcome
event is typically presented as N *separate* binary markets — so nothing structurally
couples their books, and coherence depends entirely on arbitrageurs policing across
N order books at once.

---

## 2. What would have to be true for this to be real

The mechanism's *existence* is not in question — the CTF split/merge identity is
protocol-level fact. **Four things must simultaneously hold** for it to be capturable by
us, and each is a separate way this dies:

| # | Requirement | Dies if |
|---|---|---|
| R1 | Violations **occur** at measurable frequency | Books are coherent; violations ≈ 0/day |
| R2 | Violations exceed the **cost floor** `F` | They occur but are all smaller than fees+gas |
| R3 | Violations carry **depth** at our size | Only $2 sits at the violating price |
| R4 | Violations **persist** long enough to act on | They close in <1s → this IS a latency race and we lose (H9 precedent) |

R4 is the one that most likely kills it, and it is the one our H9 verdict makes us
qualified to measure honestly. **We measure persistence explicitly rather than assuming
it.** If median violation lifetime is sub-second, H-PM is DEAD and it is dead for exactly
the reason H9 was dead — which would be a consistent, informative result, not a surprise.

---

## 3. Standing constraints (binding on every hypothesis here)

- **$0 capital during the gate.** Read-only public API access. No account funding, no
  deposits, no trades. Every number in the verdict comes from observed public quotes.
- **No manipulation strategies.** We do not create the mispricing we then capture.
- **Jurisdiction is a gating fact, not a footnote.** The operator is resident in Brazil.
  Kalshi is a CFTC-regulated US venue with KYC and geographic restrictions. **Before any
  Kalshi-dependent hypothesis (H-PM-3) advances past the read-only stage, the operator's
  eligibility must be verified from Kalshi's own terms and recorded here as an addendum.**
  H-PM-1 and H-PM-2 are single-venue and do not depend on this.
- **Execution realism is mandatory** (§5). This is the specific lesson of the scalper
  post-mortem and it is non-negotiable.
- **Order-book data only.** Mid-prices are banned as a fill proxy anywhere in this gate.

---

## 4. The cost floor `F` — measured first, before any violation is counted

**No violation may be counted until `F` is measured and cited.** This is a protocol step,
executed and recorded as an addendum before the observation window opens.

`F` is the sum of, per 1-unit pair round trip:

| Component | Source of truth | How obtained |
|---|---|---|
| Taker fee, per leg × legs | Polymarket's published fee schedule | Read from official docs; record the URL and the date read |
| Gas: split/merge + settlement | Polygon mainnet, live | Median gas price × measured gas units for the CTF calls, sampled over the observation window — not a guess |
| Redemption/claim cost | Polymarket CTF contract | Same method |
| Spread-crossing beyond top of book | Measured from L2 depth | Computed per-violation in §5, not a constant |

Two variants are reported side by side, exactly as `offline_edge_backtest.py` does for
pump.fun (real-fee vs zero-fee), because they answer different questions:

- **`F_real`** — the honest floor. Determines capturability.
- **`F = 0`** — determines whether the inefficiency *exists at all*.

The pump.fun precedent is why this decomposition is mandatory: that strategy was
**−14.5% even at zero fees**, proving a no-edge problem rather than a cost problem. If
H-PM shows violations at `F = 0` but none at `F_real`, that is a **cost verdict** and it
is a different (and more reopenable) result than a coherence verdict.

---

## 5. Execution-realism rules (the anti-scalper clauses)

The scalper's −30% stop realized at a **median −76%** because it priced exits off
1-minute klines on a 30-second poll while the underlying moved inside one candle. That was
an execution-modelling failure, not a signal failure. These rules exist so H-PM cannot
repeat it:

1. **Depth-aware, never top-of-book.** A violation is scored by walking the L2 book and
   computing the size-weighted average fill price for a target notional `S`. Reported for
   `S ∈ {$10, $50, $200}`. A violation that exists only for $1 is recorded as existing
   at $1 and **not** counted at $50.
2. **Poll interval must be smaller than the phenomenon.** Persistence (R4) cannot be
   measured at a resolution coarser than the thing being measured. The window runs at the
   fastest interval the public API permits without violating its rate limits; that
   achieved interval is recorded, and any violation whose measured lifetime is ≤ 2 poll
   intervals is flagged **resolution-limited** and reported separately — never counted as
   a confirmed persistent violation.
3. **Snapshot atomicity.** All legs of a violation must come from books fetched inside one
   snapshot window; the max intra-snapshot skew is recorded per observation. Legs fetched
   too far apart are discarded, not repaired.
4. **No look-ahead.** Violation detection uses only data timestamped at or before the
   detection instant.
5. **Both directions.** Under- and over-pricing bounds are counted separately. Reporting
   only the favourable side is a form of cherry-picking.
6. **Stale-quote discipline.** A book that has not changed across a configurable number of
   polls is flagged possibly-stale and reported separately; an "arbitrage" against a dead
   quote is not an arbitrage.

---

## 6. The hypotheses (frozen)

### H-PM-1 — Multi-outcome coherence violation (PRIMARY)

**Claim.** Across mutually-exclusive, exhaustive multi-outcome Polymarket events, the sum
of best asks falls below `1 − F_real` at capturable depth, at measurable frequency, and
persists longer than a latency race.

**Falsifiable form.** Over the confirmatory window, on the observed event universe:
`Σ ask(outcome_i) ≤ 1 − F_real` at `S = $50` occurs **≥ 1 time per event-day**, with
**median persistence ≥ 5 seconds**.

**$0 test.** Enumerate active multi-outcome events via Polymarket's public market-listing
API; for each outcome market pull the L2 order book from the public CLOB endpoint; per
snapshot compute `Σ` of size-weighted asks for each `S`; log every violation with
magnitude, depth, leg count, and first/last-seen timestamps to derive persistence.

**Kill criterion (DEAD).** Any one of:
- Zero violations at `S = $50` net of `F_real` across the full window; **or**
- Median persistence < 1 second (→ latency race, H9 precedent applies); **or**
- Violations exist only at `S ≤ $10` (→ not capturable at any size worth the operational risk).

---

### H-PM-2 — Binary complement violation (SECONDARY)

**Claim.** On single binary markets, `ask(YES) + ask(NO) < 1 − F_real`, or
`bid(YES) + bid(NO) > 1 + F_real`, at capturable depth.

**Falsifiable form.** ≥ 1 violation per 100 market-hours observed at `S = $50` with
median persistence ≥ 5 seconds.

**$0 test.** Same harness as H-PM-1, N = 2 legs. Cheaper to run and a strictly harder
bound to violate — it is included as a **control**: if H-PM-2 shows violations at a
*higher* rate than H-PM-1, the pipeline has a bug, because a 2-leg book is easier to
police than an N-leg one.

**Kill criterion.** Zero violations at `S = $50` net of `F_real`; or median persistence < 1s.

---

### H-PM-3 — Cross-venue divergence (Polymarket ↔ Kalshi) (TERTIARY, gated)

**Claim.** Logically-equivalent contracts on two venues diverge by more than combined
costs, persistently.

**Status: BLOCKED pending §3 jurisdiction check.** Additionally weaker on the merits:
requires capital on both venues simultaneously, introduces **resolution-wording risk**
(two venues can resolve "the same" event differently — that is a real, uninsurable loss
mode, not a spread), and doubles the operational surface. Recorded here for completeness
and to prevent it being re-proposed later as a novel idea.

**Kill criterion.** If ≥ 20% of sampled "equivalent" contract pairs differ in resolution
criteria on inspection, the class is DEAD on wording risk alone, independent of pricing.

---

### H-PM-4 — Resolution-lag window (TERTIARY)

**Claim.** Between the instant an outcome becomes publicly certain and the instant the
market resolves, contracts trade materially away from 0/1.

**Falsifiable form.** Median gap between public-certainty time and resolution time
is ≥ 60 s, AND during that window the certain-winner leg trades ≤ 0.97.

**Why it is ranked below H-PM-1/2, honestly.** "Publicly certain" is a judgement call, and
the moment it becomes mechanical is exactly the moment bots have it too. Strong prior that
this is a latency race wearing a costume. Test it because the data is nearly free once the
harness exists; expect it to die.

**Kill criterion.** Median certainty→resolution gap < 60 s; or winner leg median ≥ 0.99
during the window.

---

## 7. Anti-p-hack protocol

- The four hypotheses above are **the complete list**. Adding a fifth after seeing data
  requires a new dated pre-registration and a fresh observation window.
- Thresholds in §6 are frozen. Discovering that a threshold "just barely" failed is a
  FAIL, not an invitation to move it.
- `S ∈ {$10, $50, $200}` is frozen. `$50` is the decision size; the others are context.
- Multiple-comparison correction: four hypotheses tested; a PASS on any single one at the
  frozen threshold is reported **with** the fact that four were tested.
- The observation window is time-boxed in advance (§8). Extending it because results look
  marginal is prohibited.

---

## 8. Sample-size gate & timeline

- **Universe:** all active multi-outcome events meeting a minimum-liquidity floor recorded
  at window open (frozen then, not tuned later).
- **Minimum sample:** ≥ 500 event-hours of L2 observation for H-PM-1, ≥ 2,000 market-hours
  for H-PM-2, before any verdict is written.
- **Window:** opens when §4 (`F` measured and cited) and §5.2 (achieved poll interval
  recorded) are both satisfied and committed.
- **Cost:** $0. Read-only public endpoints. No capital at any stage of this gate.

---

## 9. Decision semantics — what PASS means

A PASS means: *a model-free arithmetic violation was observed, at $50 depth, net of a
measured cost floor, persisting longer than a latency race, at the pre-registered
frequency.* It means the next step is a **paper-execution stage** with the real API,
still at $0 — measuring whether an order would actually have filled.

**A PASS is explicitly NOT authorisation to deploy capital.** The scalper is the standing
precedent for why: it was funded *before* its gate returned and lost −$24.85 over 66
trades, and every dollar past the designed endpoint came from overriding the bot's own
stop rule. Capital deployment requires a separate, explicit operator decision recorded as
an addendum here, after paper execution.

A FAIL is a **useful result** and gets documented as a verdict doc with the same weight as
the Kronos and H9 verdicts. Five falsifications have been worth more than five guesses.

---

## Addenda (append-only; never edit the frozen sections above)

### Addendum 1 — 2026-08-12T22:35-03:00 — prior art found; priors revised sharply down

A research council run after this document was frozen surfaced prior art that speaks
directly to H-PM-1 and H-PM-2. **Every claim below was verified by the engine against the
primary source**, not accepted from the council seat. Claims that could NOT be verified are
labelled as such and must not be relied on.

**VERIFIED — the mechanism exists and has already been harvested at scale.**
*"Unravelling the Probabilistic Forest: Arbitrage in Prediction Markets"* — Saguillo,
Ghafouri, Kiffer, Suarez-Tangil, arXiv:2508.03474, submitted 2025-08-05. Confirmed from the
abstract: it identifies **two arbitrage types — within a single market, and spanning
multiple markets** (these are exactly H-PM-2 and H-PM-1), analyses when they existed and
were executed using on-chain order-book data, and reports **"a realized estimate of 40
million USD of profit extracted."**

**NOT VERIFIED — do not rely on these:** the council reported a ~$10.6M
simple-rebalancing split, an "8-wallet industrial operation", wallet-concentration figures,
and single-digit-second capture times. **None of these appear in the abstract**, and the
engine did not confirm them against the paper body. They are recorded here only so that a
future reader knows they were claimed and are unconfirmed.

**What this does to the hypothesis.** It does not falsify H-PM-1/H-PM-2 — it confirms the
mechanism is real and large enough to have produced $40M. What it changes is the **prior on
R4 (persistence)**: a mechanism with a documented $40M realized take is, by definition, one
that professional actors are already watching. The probability that violations sit around
long enough for a non-colocated operator to act has gone **down**, not up.

The frozen kill criteria in §6 are unchanged and remain exactly right — R4 is already
written as a kill condition. This addendum raises the expected outcome, not the bar.

**A cost-regime caveat that cuts the historical figure down.** The $40M was realized over a
period when Polymarket charged **no taker fee**. A category-based taker-fee schedule has
since been introduced. Because `F` enters the bound directly (`Σ ask < 1 − F`), a nonzero
`F` **strictly shrinks** the set of capturable violations relative to the period the paper
measured. Therefore: **the $40M is an upper bound on a now-taxed opportunity, not a
forecast.** The exact schedule and its start date are **[UNVERIFIED — primary source
needed]**; §4 already requires measuring `F` from Polymarket's own published schedule with a
cited URL before the window opens, which resolves this. Note the fee formula is reported to
peak at p = 0.50 — i.e. `F` is **largest exactly where coherence violations are most
likely to sit**. Confirm this when measuring `F`; if true, it is a material adverse fact.

### Addendum 2 — 2026-08-12T22:35-03:00 — H-PM-5 added (candidate, NOT yet frozen)

**H-PM-5 — favourite-longshot fade.** Prediction-market contract prices exhibit a
favourite-longshot bias: cheap contracts win less often than their price implies, expensive
contracts slightly more often.

**VERIFIED** from the authors' own summary (Bürgi, Deng & Whelan, *"The economics of the
Kalshi prediction market"*, VoxEU, 2026-02-18, summarising CEPR DP20631), over **300,000+
contracts from Kalshi's API**:
- *"cheap contracts win less often than their price suggests and more expensive contracts
  win slightly more often"*;
- *"if a 5 cent contract only wins 2% of the time, it loses 60% of the money invested. The
  95 cent contract that is on the other side wins 98% of the time, which gives its investors
  a small positive profit rate"*;
- *"the average pre-fee return on a contract is still minus 20%"*;
- **"Takers lose almost 32% on average, while makers have an average loss of about 10%."**

**Three reasons this is a candidate and not yet a frozen hypothesis:**

1. **Both roles lose on average.** Makers −10%, takers −32%. The "small positive return" is
   confined to the expensive-contract bucket; it is not a positive-sum position. Any test
   must isolate that bucket and survive on its own.
2. **The payoff skew is the exact shape that blows up.** Buying at 95c to win 5c risks 19
   units to gain 1. Break-even needs ~95% accuracy; one unexpected loss erases ~19 wins.
   This project has already been burned by a skewed payoff whose realized tail was far worse
   than modelled (the −30% stop that realized at a median −76%). A test of H-PM-5 must report
   **worst-case drawdown and the full loss distribution**, never mean return alone.
3. **The authors make no trading claim.** Their stated conclusion is about whether Kalshi
   prices are unbiased probability estimates for policy and business use. Reading a
   profitable strategy out of it is our inference, not their finding.

**Post-fee status:** the column includes a figure titled *"Post-fee return across price
range sub-samples for 300,000 contracts"*, so post-fee returns were analysed — but the
engine **could not read the figure's values**. Whether the expensive-contract bucket is
positive **after fees, for a taker** is therefore **[UNVERIFIED]** and is the single
determining question for this hypothesis. It must be resolved from the paper body before
H-PM-5 is frozen.

**Jurisdiction:** H-PM-5 as evidenced is a **Kalshi** result. §3's Brazil/KYC eligibility
check therefore binds it exactly as it binds H-PM-3. Whether the same bias holds on
Polymarket is an open question and would require its own measurement.

**Status: CANDIDATE.** Freezing H-PM-5 requires (a) the post-fee taker figure resolved from
the paper body, and (b) the §3 jurisdiction check completed. Until both are done, no test
effort is spent on it.

### Addendum 3 — 2026-08-12T22:55-03:00 — §4 cost floor MEASURED; §8 window may open; hunting ground INVERTED

**§4 is now satisfied for the fee component.** Read from Polymarket's own documentation,
`https://docs.polymarket.com/trading/fees`, fetched 2026-08-12:

> `fee = C × feeRate × p × (1 - p)` — where `C` = shares traded, `p` = share price.
> *"Makers are never charged fees. Only takers pay fees."*
> *"Fees are rounded to 5 decimal places. The smallest fee charged is 0.00001 USDC."*

| Category | Taker `feeRate` | Maker fee | Maker rebate |
|---|---|---|---|
| Politics · Finance · Tech · Mentions | **0.04** | 0% | 25% |
| Sports | 0.05 | 0% | 15% |
| Economics · Culture · Weather · Other | 0.05 | 0% | 25% |
| Crypto | **0.07** | 0% | 20% |
| **Geopolitics / world events** | **0%** | 0% | — |

No effective date is stated on the page.

**Derivation of `F` for a coherence trade.** Buying one share of each of `N` outcomes costs
`Σ pᵢ` and pays exactly $1. Since every leg is a taker buy, the total fee per 1-unit basket is

```
F(N, p) = feeRate × Σᵢ pᵢ(1 − pᵢ)
```

and the arbitrage is only real when the violation `δ = 1 − Σ pᵢ` satisfies **`δ > F`**.

**Closed form for `N` equally-likely outcomes** (`pᵢ = 1/N`): `Σ pᵢ(1−pᵢ) = 1 − 1/N`, so

```
F = feeRate × (1 − 1/N)      →  F → feeRate as N → ∞
```

| Shape | `Σ pᵢ(1−pᵢ)` | `F` @ 0.04 | `F` @ 0.07 |
|---|---|---|---|
| 2 legs @ 0.50/0.50 | 0.500 | **2.00¢** | 3.50¢ |
| 2 legs @ 0.70/0.30 | 0.420 | 1.68¢ | 2.94¢ |
| 2 legs @ 0.90/0.10 | 0.180 | **0.72¢** | 1.26¢ |
| 2 legs @ 0.97/0.03 | 0.058 | **0.23¢** | 0.41¢ |
| 5 legs @ 0.20 each | 0.800 | 3.20¢ | 5.60¢ |
| 10 legs @ 0.10 each | 0.900 | **3.60¢** | 6.30¢ |

**This inverts §1's stated expectation and is the most important thing in this addendum.**
§1 argued multi-outcome events (H-PM-1) were "the more promising case" because nothing
structurally couples N separate books, so coherence depends on arbitrageurs policing all of
them at once. That reasoning about *policing* still stands — but the fee structure runs the
other way, and hard:

- **`F` grows monotonically with leg count.** Every added leg adds another `pᵢ(1−pᵢ)` term.
  A 10-leg basket must clear **3.6¢** where a 2-leg one clears 2.0¢.
- **`F` is maximised at `p = 0.50` and vanishes at the extremes**, because `p(1−p)` does.
  A 2-leg market at 0.97/0.03 costs **0.23¢** — nearly **9× cheaper** than the same market
  at 50/50.

So the cheapest place to find a capturable violation is a **2-leg, lopsided market**, not a
balanced multi-outcome one. That is also plausibly where books are thinnest and stalest — the
two effects may point the same way. **No hypothesis is re-ranked on this reasoning** (that
would be exactly the p-hacking §7 prohibits); H-PM-1 and H-PM-2 stay as frozen, both are
measured, and price-shape is recorded per observation so the relationship can be *reported*
rather than assumed.

**Geopolitics markets carry `feeRate = 0`.** For that category `F` reduces to gas alone. This
is the closest thing to a zero-fee regime still available and must be reported as its own
stratum — it is the only place where the historical zero-fee `$40M` result (Addendum 1) is
still cost-comparable.

**G7 verified — the $0 test is actually runnable.** Endpoints confirmed reachable
unauthenticated on 2026-08-12:
- `https://gamma-api.polymarket.com/markets?limit=2&closed=false` → **HTTP 200**, 13,801 B, 0.51 s
- `https://clob.polymarket.com/` → **HTTP 200**
- `https://clob.polymarket.com/sampling-markets` → **HTTP 200**, returns `condition_id`,
  `question_id`, and per-market `minimum_order_size: 5`, `minimum_tick_size: 0.001`.

**`minimum_tick_size = 0.001`** means the smallest expressible violation is 0.1¢. Against a
lopsided-market `F` of 0.23¢, a capturable violation is **≥3 ticks** — expressible, but not
by much. Against a 10-leg `F` of 3.6¢ it is **36 ticks**, which is a very large public dutch
book.

**Still outstanding before §8's window opens** (§4 requires all cost components, not just
fees):
1. **Polygon gas** for the split/merge/redeem CTF calls — measure median gas price × measured
   gas units over the observation window; do not assume.
2. **Whether merge/redeem carries any protocol fee** beyond gas — resolve from the CTF
   contract or Polymarket docs.
3. **`minimum_order_size: 5` semantics** — 5 shares or 5 USDC? This directly determines
   whether the frozen `S = $10` depth tier is even expressible, and must be resolved before
   the first observation is scored.

Items 1–3 are measurements, not judgements. Until they are recorded here, the window in §8
remains closed and no violation may be counted.

### Addendum 4 — 2026-08-12T23:05-03:00 — PILOT RUN (N=240 observations). Not a verdict.

Collector implemented at `scripts/pm_gate/collect.py` (read-only, no account, no signing).
First live run: **40 markets × 2 directions × 3 notionals = 240 observations, 1 round.**

**This is a pilot, not the confirmatory window.** §8 requires ≥500 event-hours / ≥2,000
market-hours. Nothing below is a verdict, and the frozen kill criteria are untouched.

| Direction | S | n | fully filled | median edge | best edge | violations |
|---|---|---|---|---|---|---|
| buy_all | $10 | 40 | 40 | −0.0014 | −0.0011 | **0** |
| buy_all | $50 | 40 | 40 | −0.0014 | −0.0011 | **0** |
| buy_all | $200 | 40 | 40 | −0.0020 | −0.0011 | **0** |
| sell_all | $10 | 40 | 40 | −0.0014 | −0.0011 | **0** |
| sell_all | $50 | 40 | 40 | −0.0014 | −0.0011 | **0** |
| sell_all | $200 | 40 | 40 | −0.0014 | −0.0011 | **0** |

**Finding 1 — books are quoted to within roughly one tick of perfect coherence.**
Median edge −0.0014 and best −0.0011 mean `Σ ask` sits about **0.11–0.14¢ above** the
break-even bound, and the mirror `Σ bid` sits about the same distance below it. With
`minimum_tick_size = 0.001` (0.1¢), the book is straddling $1.00 **at the minimum
expressible increment**. This is consistent with Addendum 1's $40M: the opportunity appears
to have been compressed to the tick floor by the actors who extracted it.

**Finding 2 — at these prices the fee is NOT the binding constraint; the tick floor is.**
Measured median `fee_total` = **0.00044** (0.044¢) — well below one tick. Because the sampled
universe is lopsided politics markets, `p(1−p)` is small and Addendum 3's fee penalty largely
evaporates. That yields a **cleaner formulation of the hypothesis than §1 states**:

> Where `F < tick_size`, *any violation large enough to be expressible at all* (≥1 tick)
> already clears the fee floor. The question collapses from "is the violation bigger than the
> fees?" to **"does the book ever cross at all?"**

This does not change any frozen threshold — it sharpens what the frozen R4 test is really
measuring. It also means Addendum 3's "lopsided markets are cheaper" conclusion holds for a
second, independent reason.

**Finding 3 — §5.3's atomicity check must use wall-clock, not the book timestamp.**
Reported `book_ts_skew` was **0.000 s median / 0.001 s max** across all 240 observations —
implausibly perfect, so the CLOB's `timestamp` field is **not** a per-book capture time and
cannot serve as the intra-snapshot skew measure §5.3 requires. The honest figure is the
**wall-clock fetch span: 0.406 s median, 0.488 s max** for a 2-leg basket. §5.3 is therefore
satisfied using `fetch_span_s`, and `book_ts_skew_s` is retained only as a diagnostic. A
0.4 s two-leg span also sets the practical ceiling on poll rate for §5.2.

**Finding 4 — universe was 100% `politics`.** The tracked set came from the first CLOB
`/markets` pages and is unrepresentative. The confirmatory window must stratify across
categories, and **must include the `geopolitics` stratum specifically**, since Addendum 3
established it carries `feeRate = 0` — the only remaining regime cost-comparable to the
zero-fee period in which the $40M was extracted.

**Consequences for the window (§8) — still not open.** Blockers 1–3 from Addendum 3 stand
(gas units for CTF calls, merge/redeem fee, `minimum_order_size` semantics), plus:
5. Stratified universe construction across all fee categories, incl. geopolitics.
6. Multi-round persistence measurement — a single round cannot measure R4 at all.

### Addendum 5 — 2026-08-18T15:15-03:00 — 81,000 observations analysed. STILL NO VERDICT.

Collection run completed 2026-08-13T00:15-03:00: 150 rounds × 90 markets × 6
(2 directions × 3 notionals) = **81,000 observations, 0 violations**, clean exit.
Analysis at `scripts/pm_gate/analyze.py`.

**Sample adequacy — the reason this is not a verdict.** 81,000 rows is a large row
count and a *small* time sample: 90 markets over a 0.85 h wall-clock span is
**76.1 market-hours**, or **3.8%** of the ≥2,000 market-hours §8 requires. §8
thresholds on elapsed coverage precisely because persistence is a time property;
dense polling does not substitute for it. The frozen kill criteria are untouched.

**The fee-free stratum is the decisive one, and it is the cleanest result so far.**
Where `feeRate == 0` the bound reduces to `Σ price` versus `1.0` with **no cost term
at all** — the pure form of "does the book ever cross?", with nothing to hide behind.

| fee-free (rate = 0) | value |
|---|---|
| fully-filled observations | **7,904** |
| median edge | −0.01000 |
| **maximum edge ever observed** | **−0.00100 — exactly one tick** |
| observations sitting exactly one tick from crossing | **606** |
| **crossings** | **0** |

**606 times the book sat exactly one tick from a free lunch, and not once did it
cross.** The distribution has a hard ceiling at exactly one minimum price increment.
Combined with Addendum 4's finding that `F < tick_size` at lopsided prices, the
operative constraint looks like the **tick floor**, not the fee: a violation would
require someone to quote *through* the minimum increment, which was never observed.

**Correction to Addendum 4's near-miss figure.** The analysis first reported "0
near-miss observations". That was a strict-inequality artifact of the threshold
(`edge > −0.001` excludes exactly −0.00100, which is the observed maximum). The
correct statement is the one above: 606 observations at exactly one tick, zero past it.

**An illiquid stratum exists and is deliberately NOT filtered out.** 1,171 rows
(in `tech` and `unknown`) show asks summing to ≈1.95 and bids to ≈0.03 — roughly
95¢-wide spreads on markets with no real liquidity. All 200 markets sampled for
structure were confirmed to be genuine `('No','Yes')` complementary pairs, so these
are untradeable rather than malformed. **They are not excluded**, because filtering
baskets on `sum_price` would mean filtering on the very quantity under measurement
and could discard a genuine large violation. They are reported as their own stratum
instead. They cannot manufacture a violation — their edge is hugely negative.

**Depth degrades materially at the top notional**: fill rates at S=$200 fall to 75%
(culture sell) and 44% (unknown sell), versus ~100% at S=$10–50. The frozen $50
decision size is comfortably fillable; $200 often is not.

**Scope gap — H-PM-1 is NOT yet under test.** The collector currently scores binary
complements only (H-PM-2). Multi-outcome baskets require grouping neg-risk events,
which is not implemented. All results above speak to H-PM-2 alone; H-PM-1's ≥500
event-hours requirement has **0%** coverage.

**Outstanding before §8's window can close:**
1. CTF gas *units* (gas price is measured at ~278 gwei median; per-call units are not).
2. Whether merge/redeem carries a protocol fee beyond gas.
3. `minimum_order_size` semantics (5 shares or 5 USDC — decides whether S=$10 is expressible).
4. neg-risk event grouping, to put H-PM-1 under test at all.
5. ~26× more collection time for H-PM-2.

### Addendum 6 — 2026-08-20T19:50-03:00 — §8 WINDOW CLOSED. H-PM-2 IS DEAD.

Second collection run completed 2026-08-19T01:12-03:00: 300 rounds × 250 markets
× 6 = **450,000 observations, 0 violations**, clean exit.

**Coverage: 2,495 market-hours = 124.8% of §8's ≥2,000 requirement.** The window
is closed and the sample is adequate.

**The §6 kill criterion for H-PM-2 — "zero violations at S=$50 net of F_real" —
is MET.** 135,810 fully-filled observations at S=$50, zero violations. Global
maximum edge across all 399,065 fully-filled observations is **exactly −0.001000**,
one tick; 2,531 observations sat exactly there and **none ever went past it**.

The fee-free stratum (45,000 observations, `base_fee == 0` API-confirmed) makes
this independent of our cost model: with **no cost term at all**, max edge is
still exactly −0.00100 and crossings are **0**. This is a coherence verdict, not
a cost verdict — the same category as pump.fun's −14.5% at zero fees.

**Verdict doc: `docs/strategies/2026-08-20-h-pm-2-gate-verdict.md`.**

H-PM-1 remains UNTESTED (0% coverage — neg-risk grouping never implemented).
H-PM-3 and H-PM-5 remain blocked as previously recorded.

### Addendum 7 — 2026-08-20T20:45-03:00 — H-PM-1 under test at last; assemblability is the story

Collector: `scripts/pm_gate/collect_events.py`. Neg-risk grouping solved via Gamma
`/events`: a negRisk event carries N binary markets, each with `clobTokenIds` and a
`groupItemTitle`; the basket is one YES share of every outcome, which costs
`Σ ask_i` and pays exactly $1 because exactly one outcome resolves true.

The sell-side bound is deliberately NOT asserted for multi-outcome baskets: minting
a complete set across N outcomes goes through Polymarket's **NegRiskAdapter**, not a
plain CTF split, so the mirror inequality is a different operation. Not asserted
beats asserted wrongly.

**FINDING — roughly 90% of multi-outcome events cannot be assembled at all.**
Probing 30 events of ≤24 legs: only **3 had asks present on every leg**. The failure
is **flat across event size** — one assemblable event each in the 3–6, 7–12 and 13–24
leg buckets — so this is general illiquidity, not a large-N effect. The three
128-leg presidential events never assembled once.

A basket with a missing leg is **not an arbitrage**: if outcome *i* has no asks at
any price, buying the other N−1 legs pays $1 *unless i wins*. That is a bet, not a
locked position, and it is out of scope. The collector correctly skips these rather
than recording a cheap basket that could never be bought.

**This is an R3 (depth) failure at the structural level**, and it applies before any
pricing question is asked.

**Pilot on the assemblable subset** (12 events, 9 scored observations):

| legs | S | Σ ask | fee | edge |
|---|---|---|---|---|
| 13 | $10 | 1.0254 | 0.0191 | −0.0444 |
| 13 | $200 | 1.0330 | 0.0196 | −0.0526 |
| 7 | $10 | 1.0138 | 0.0244 | −0.0383 |
| 7 | $200 | 1.2180 | 0.0374 | −0.2554 |
| 5 | $10 | 1.0173 | 0.0431 | −0.0604 |

Two things to note. **`Σ ask` is always > 1** (1.014–1.218), so there is no violation
even at **zero fees** — the books are coherent before cost enters. And the measured
fees of **1.9–4.3¢** land squarely in the range Addendum 3 derived for multi-leg
baskets, confirming that derivation empirically.

Depth degrades sharply with size: the 7-leg OpenAI basket costs 1.0138 at S=$10 and
**1.2180 at S=$200** — 20¢ of additional sweep cost.

**§1's stated premise is now wrong on three independent counts.** It argued
multi-outcome was "the more promising case" because nothing structurally couples the
N books. In fact: (a) `F` grows monotonically with leg count (Addendum 3); (b) the
**NegRiskAdapter does structurally couple them** — the `neg_risk` flag exists exactly
for that; and (c) ~90% cannot be assembled regardless. This is recorded, not acted
on — no hypothesis is re-ranked mid-flight (§7).

**Window running:** 120 events, 2,469 legs, 300 rounds × 120 s, ~33 observations per
round. Projected coverage is only ~11 assemblable events × 10 h ≈ **110 event-hours
against §8's ≥500**, so this run will NOT be sufficient on its own. Assemblability
fluctuates over time, so the achieved figure is measured from the data rather than
assumed. **No verdict on H-PM-1 until §8 is satisfied.**
