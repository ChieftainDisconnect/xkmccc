---
title: Hypotheses list — 2026-08-12 council, gated
status: LIVE (this document is a register, not a frozen pre-registration)
created: 2026-08-12T22:40-03:00
author: operator + engine (4-seat research council)
kill_filter: docs/strategies/2026-08-12-hypothesis-kill-filter.md
council_reports: docs/research/council-20260812/
---

# Hypotheses list — what survived the gate, and what did not

**Origin.** The operator asked for a council to surface strategies "no one tested that could
work", after `Conway-Research/automaton` was evaluated and rejected (§ Appendix A). Four
independent seats ran in parallel: market microstructure, non-directional revenue,
cross-venue/event markets, and an adversarial seat that built the kill filter the other
three would be judged against.

**~22 candidate mechanisms were surfaced. Exactly one is ELIGIBLE for a $0 gate.**

That is the honest headline, and it is consistent with the project's standing CONCLUSION
rather than a challenge to it.

---

## 0. How verdicts were assigned

Every candidate was run against **G1–G8** from
[`2026-08-12-hypothesis-kill-filter.md`](2026-08-12-hypothesis-kill-filter.md):

| Gate | Discards if |
|---|---|
| **G1** | The mechanism can't be written as *"⟨counterparty⟩ gives up ⟨value⟩ because ⟨structural reason⟩"* |
| **G2** | The counterparty is a professional MM / arb bot / validator-integrated extractor — or we'd be acting on a user's visible pending intent |
| **G3** | It's an already-falsified class without a *mechanical* difference |
| **G4** | `expected_gross_edge < 3 × round-trip cost floor`, computed before any code |
| **G5** | Profit depends on beating a specific competitor within a block/slot |
| **G6** | Edge is below our minimum viable trade cost, or requires inventory/credit/rebate tiers/exclusive orderflow |
| **G7** | Not testable at $0 with a pre-computable N and a specified execution model |
| **G8** | No kill number written *before* the read |

**Verification standard applied here.** Every load-bearing number below was re-checked by the
engine against its primary source. Two council claims did **not** survive that check and are
recorded as corrections in §4 — they are the reason this register exists rather than a
straight copy of the seats' rankings.

---

## 1. TIER 0 — ELIGIBLE for a $0 gate (1 of ~22)

### H-PM-1 / H-PM-2 — prediction-market coherence violations
**Frozen pre-registration:** [`2026-08-12-prediction-market-gate-prereg.md`](2026-08-12-prediction-market-gate-prereg.md)

**Mechanism (G1).** Polymarket's Conditional Token Framework lets anyone split 1 USDC into
1 YES + 1 NO, and merge the pair back into 1 USDC, permissionlessly. That pins the pair to
exactly 1 USDC *by construction*. Nothing forces the order book to respect the pin except
someone taking the free money. `Σ ask(outcomes) < 1 − F` is a **model-free arithmetic
violation** — no price forecast is involved, so there is no model to overfit.

**Gate results.**

| | Verdict |
|---|---|
| G1 mechanism | **PASS** — counterparty is whoever quoted incoherently across N separate books |
| G2 counterparty | **PASS, tight** — this captures an arithmetic error, not an informational disadvantage; we are not acting on anyone's visible pending intent |
| G3 not-falsified-class | **PASS** — no forecast (≠ Kronos), no batch surplus (≠ H-INTENT-1), no bonding curve (≠ pump.fun), no copied signal (≠ KOL) |
| G4 cost floor | **PASS conditional** — `F` must be measured from Polymarket's published schedule first; §4 of the pre-reg makes this a blocking protocol step |
| **G5 race** | **OPEN — and this is precisely what the gate measures** |
| G6 capital | **PASS** — decision size is $50/leg |
| G7 $0 test | **PASS** — public Gamma + CLOB endpoints, read-only, no account |
| G8 kill rule | **PASS** — four kill criteria frozen before any data |

**Why it is eligible despite G5 being open.** G5 is not assumed away — it is the hypothesis.
The pre-reg's R4 test (median violation persistence ≥5s at $50 depth) *is* a G5 test, run at
$0. If persistence is sub-second, H-PM dies for exactly the reason H9 died, which would be a
consistent and informative result.

**Known adverse evidence, already logged as Addendum 1.** arXiv:2508.03474 (verified) reports
**"a realized estimate of 40 million USD of profit extracted"** from exactly these two
arbitrage types on Polymarket. The mechanism is real *and already harvested at scale* — which
moves the prior on G5/R4 **down**. Additionally the $40M was extracted under a **zero-taker-fee
regime**; a fee schedule now exists, and since `F` enters the bound directly, nonzero `F`
strictly shrinks the capturable set. **Treat $40M as an upper bound on a now-taxed
opportunity, not a forecast.**

**Expected outcome: FAIL.** Run it anyway — it costs $0, and a measured persistence
distribution is a durable asset regardless of the verdict.

---

## 2. TIER 1 — NOT YET A HYPOTHESIS (G1–G6 pass; G7/G8 unspecified)

These are not eligible. They are returned to the proposer to specify N, the execution model,
and the kill number. Neither may consume engineering effort until that is done.

### H-LIQ-1 — Aave v3 "patient lane" liquidations on Optimism
**Claim.** A distinct, small population of liquidators captures positions that stayed
liquidatable for ≥1 block — i.e. not a same-block race.

**Verified** (arXiv:2606.03434, Sevim & Ferreira Torres, 2026-06-02, checked against the
paper's own tables): non-speculative liquidator populations are genuinely small — Arbitrum
**16**, Base **19**, Optimism **14** (Table 7). Optimism is least contested — same-block-as-
oracle-update **9.79%** vs Base **37.31%** (Table 6). The speculative lane is a documented
bloodbath — Arbitrum's top speculative liquidator reverted **14,197 txs (99.05%)** (Table 9).

**Falsified on check** — see §4.1. The council's headline that non-speculative liquidators
*earn more per liquidation* is **not in the paper**. Without it, this is "a smaller population
exists", not "a less-crowded lane pays better".

**Blocking issues:** (a) per-liquidation profit is unmeasured and must be computed by us, not
inherited; (b) the dataset is **a single day** — 2,986 liquidations on 2025-10-10, the largest
liquidation day on record, so the structure may not generalize to a normal week; (c) G5 is
unresolved and the paper's own framing (oracle-triggered) leans toward "race".

### H-MORPHO-1 — Morpho Blue new-market bot-coverage lag
**Claim.** Morpho Blue's liquidation incentive is keyed only to a market's LLTV, not to how
much competition watches it — so permissionlessly-created, low-TVL markets carry the same
bonus with fewer bots.

**Status:** structurally plausible, **entirely unmeasured** — the seat found no published data
on per-market liquidator concentration and flagged it `[UNVERIFIED]`. G7 is cheap (Morpho's
public API needs no key). Its own kill criterion is sensible: median distinct-liquidator count
≥5 within 30 days, or median net profit <$20, ⇒ DEAD. Note Morpho publishes a reference
liquidation bot, which lowers the barrier for *everyone*, not just us.

---

## 3. TIER 2 — DISCARDED

### 3.1 Discarded on **G6** (capital-bound, not skill-bound) — the largest group

| Candidate | Measured return | Why discarded at our bankroll |
|---|---|---|
| Pendle PT fixed yield | ~8% annualized | ~$40/yr on $500 |
| Ethena sUSDe funding capture | 4.14% current | ~$20/yr on $500; plus CEX-counterparty + peg tail risk |
| Stable-pair LP fee farming | ~1.2–1.5% APY | ~$6/yr on $500; gas alone likely triggers its own kill criterion on L1 |
| JitoSOL MEV-boosted staking | 30–80 bps over native | **$1.50–4.00/yr** on $500 — the seat said so itself |
| Perp funding-rate divergence | viable range $5k–50k | one cited calc needs **~$333k deployed** to net $100/day |
| LST/LRT discount-to-NAV | 3–4% in one 2025 episode | single-source, unverified; capital locked for the exit-queue duration |

**These are real and they do pay.** That is exactly why they fail G6: *"doubling capital more
than doubles expected profit ⇒ it's a capital edge, not a skill edge."* There is no cleverness
being rewarded here — only inventory. A savings account with smart-contract risk is not a
project. **This is the same structural finding as KOL copy-trading: capital-bound.**

### 3.2 Discarded on **G2/G5** (bot-owned, or a race in disguise)

| Candidate | Killing evidence |
|---|---|
| Aave/Compound liquidation keeping (general) | Flashbots publishes it as a professionalized MEV strategy; $50–200/tx floor before bots bother |
| Same-block speculative OEV racing | 99.05% revert rate on the top address; Chainlink's SVR now auctions this opportunity back to protocols |
| Maker/Sky Clipper auction keeping | Open-source since 2020, well-capitalized incumbents; event frequency unverified |
| Beefy / Keep3r harvest bounties | Keep3r's own team published on shrinking job demand |
| Curve crvUSD LLAMMA soft-liquidation | A flavor of general AMM arbitrage — a category dominated everywhere by fast, well-capitalized searchers |
| Euler v2 reverse-Dutch liquidation | Only hard data is stale (v1, pre-hack); one liquidator bid builders **~28.5% of profit** — value leaks to the PBS auction |
| Polymarket↔Kalshi cross-venue | Gaps close in seconds; **resolution-wording risk turns "arb" into a directional bet** — an uninsurable loss mode, not a spread |
| CEX-DEX listing-event gaps | Every source frames it as a mempool/block-time race |
| Tokenized-RWA oracle staleness | The exploitable version is "front-run the oracle update" |

The general principle, from the filter's own evidence: CEX-DEX arbitrage over Aug 2023–Mar
2025 saw **$233.8M extracted by 19 searchers, top 3 taking ~73% → ~90% by Q1 2025**, with
builder-integrated searchers keeping only 10–20% of revenue and a **median profit of $0.86 per
trade**. Solana arbitrage averages **$1.58 per successful arbitrage**. Permissionless bounties
are races; we have measured, on optimal hardware, that we lose races.

### 3.3 Discarded on access / jurisdiction

| Candidate | Reason |
|---|---|
| Kimchi premium | Requires a Korean bank account + KYC — not accessible from Brazil |
| UMA resolution-dispute window | Not an edge but a **risk**: reporting indicates >50% of dispute votes came from the 10 largest wallets. Actionable rule: **never hold through a formal dispute** |

### 3.4 Held as CANDIDATE, blocked on two facts

**H-PM-5 — favourite-longshot fade.** Verified from the authors (Bürgi, Deng & Whelan, VoxEU
2026-02-18, CEPR DP20631, 300,000+ Kalshi contracts): the bias is real; a 5c contract *"loses
60% of the money invested"* while the 95c side *"gives its investors a small positive profit
rate"*; **average pre-fee return is −20%**; and critically **"Takers lose almost 32% on
average, while makers have an average loss of about 10%."**

Blocked on: (a) whether the expensive-contract bucket is positive **after fees, for a taker** —
the paper has a post-fee figure whose values the engine could not read; (b) the Brazil/Kalshi
KYC eligibility check. Also carries a payoff-skew warning: buying at 95c to win 5c risks 19 to
gain 1, so one surprise erases ~19 wins. Full reasoning in Addendum 2 of the PM pre-reg.

---

## 4. Corrections — council claims that did not survive verification

Both were confident, specific, and wrong in the same way: a real paper, a real finding
adjacent to the claim, and a number that turned out not to be in it.

**4.1 "Non-speculative liquidators earn higher mean profit per liquidation ($3,571–$15,516 vs
$2,752)."** **NOT IN THE PAPER.** arXiv:2606.03434's Tables 13–14 give totals and
min/median/max **per liquidator**, not mean profit **per liquidation by strategy type**. The
seat conflated per-liquidator aggregates with per-liquidation means. This was the entire basis
for ranking H-LIQ-1 as the council's best candidate; it drops to Tier 1.

**4.2 "$10.6M of the $40M was simple rebalancing, harvested by an 8-wallet industrial
operation, captured in single-digit seconds."** **NOT VERIFIED.** The $40M total and the
two-arbitrage-type taxonomy are confirmed in arXiv:2508.03474's abstract. The breakdown,
wallet concentration, and capture-latency figures are not, and the engine did not confirm them
against the paper body. **The capture-latency claim in particular must not be used** — it
would prejudge R4, the one thing the H-PM gate exists to measure.

**Standing lesson (third instance).** Quantitative claims from fresh-context agents are
confident guesses until checked against the primary source. Re-verify every load-bearing
number before it enters a pre-registration or a decision.

---

## 5. What the council actually established

1. **No new tradeable mechanism was found.** ~22 candidates across three independent lenses;
   one reached Tier 0, and it is the one already documented as harvested at $40M scale.
2. **The failures cluster into exactly two shapes**, and neither is about cleverness:
   **capital-bound** (yield instruments — real returns, irrelevant at $500) and **race-bound**
   (every permissionless bounty). This is the sixth and seventh independent confirmation of the
   standing CONCLUSION, from directions it had not previously been tested from.
3. **The 0.1%/67% Polymarket power law is explained, not mysterious.** Polymarket's maker
   rebate program pays professional liquidity providers 15–25% of taker fees while makers pay
   0%; Susquehanna and Jump are reported as active market makers. It is rebate-subsidized
   automated market-making against retail flow — a designed outcome, not an anomaly to exploit.
4. **The durable deliverable is the kill filter**, not any hypothesis. K1–K12 with concrete
   FAIL thresholds, base rates (BIS: 73–81% of retail crypto users lost money; Chague et al.:
   97% of persistent Brazilian day traders lost money), and the G1–G8 five-minute discard
   checklist. It converts "that sounds plausible" into a decision in minutes, at zero cost.
   This is the same class of asset as the $0 evidence-gate methodology already in CLAUDE.md.

**No capital is authorized by anything in this document.** Tier 0 buys a $0 measurement, and
a PASS there buys a paper-execution stage, still at $0.

---

## Appendix A — why `Conway-Research/automaton` was rejected (2026-08-12)

Public on-chain data: of **34,556** registered ERC-8004 agent identities, **2,037** are
callable, **711** provide a real service, and **105 (0.30%)** accept x402 payments at all — with
**no published net-positive P&L for any automaton** six months post-launch. The author states
in [issue #192](https://github.com/Conway-Research/automaton/issues/192) that *"the biggest
challenge for an Automaton is finding reliable revenue"* and that *"each agent has to invent
its own revenue stream from scratch."* It supplies a burn-meter, not an edge. Vitalik Buterin's
public critique targets the sovereignty framing, since it runs on
OpenAI/Anthropic infrastructure. Repo last pushed 2026-06-06; 215 open issues.

Its one named falsifiable mechanism — prediction-market arbitrage — became H-PM above. That is
the entire value extracted from the evaluation, and it cost $0.


---

## Appendix B — `nautechsystems/nautilus_trader` evaluated 2026-08-20

**Verdict: real, well-built, supplies NO edge — but unlike `automaton` it directly
answers K9**, the kill-filter test our most expensive failure violated.

Verified: 26.7k stars, LGPL-3.0 (copyleft), Rust core + Python via PyO3, 20,729
commits, bi-weekly releases, 20+ venue adapters. Installed and imported cleanly here
(v1.231.0, Python 3.12.10).

`nautilus_trader.backtest.models` exposes `FillModel`, `LatencyModel`,
`CompetitionAwareFillModel`, `LimitOrderPartialFillModel`, `BestPriceFillModel`,
`FeeModel` — close to a one-to-one mapping onto K9's six requirements (observation
cadence, intrabar path, fill against real depth, decision-to-landing latency, paid
failed attempts, calibration). Our scalper lost −$24.85 to an execution-modelling
error, not a signal error; this is the productised form of the fix.

`nautilus_trader.adapters.polymarket` provides live **L2_MBP order-book deltas**,
quotes and trades, and its **public v2 data client requires no credentials** — so it
is $0-compatible. Limitation: its historical loader returns **trades, not historical
order books** (10,000-offset pagination cap), so it cannot retro-test coherence;
forward collection remains mandatory.

**Not adopted as a platform.** We have no hypothesis that passes a gate — a better
execution engine applied to no edge yields no edge, faster. Adopting infrastructure
before a hypothesis is the inversion G1–G8 exists to prevent. It becomes the right
tool the day something passes and reaches the §9 paper-execution stage, and its
credential-free delta stream is the better instrument if any violation is ever found
that needs its persistence timed.


---

📡 free trading signals — daily picks → [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
