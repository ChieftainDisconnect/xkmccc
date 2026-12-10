# The Kill Filter — adversarial seat, blockchain-navigator research council

**Author:** adversarial seat · **Date:** 2026-08-12 (Rio, UTC−3)
**Purpose:** the standing test battery every new hypothesis must survive *before* it earns $0-gate engineering effort, and long before it earns a single lamport of capital.
**Status of the project's own record:** six hypothesis classes tested, six falsified (H9 latency arb, Kronos ML signal, H-INTENT-1 intent-MEV, pump.fun entry at both stages, KOL copy-trading, rug-classifier-as-product). This filter is built so that the seventh does not cost anything to kill.

**Reading note on jargon.** Every technical term is glossed at first use. *Edge* = expected profit per trade before costs. *EV* = expected value, the average outcome per trade after costs. *Slippage* = the gap between the price you saw and the price you got. *Adverse selection* = the systematic tendency for the person willing to trade with you to know something you don't. *Latency* = the delay between deciding and landing on-chain.

---

## 0. How to use this document

1. Write the hypothesis as one falsifiable sentence.
2. Run **§4 (Falsifiability Standard)** first — it is a 60-second discard gate. Most ideas die here at zero cost.
3. Survivors run the **§1 Kill Filter (K1–K12)**. Each test has a *concrete FAIL threshold*. **Any single FAIL kills the hypothesis.** There is no "mostly passed".
4. Only hypotheses that clear all twelve get a frozen pre-registration in the style of `docs/strategies/2026-07-17-successor-hypotheses-prereg.md`, and only then does anyone write code.

A note on thresholds: where a threshold comes from published evidence, the evidence and URL are given. Where a threshold is a **project convention** (a judgment call, not a literature number), it is labeled `[CONVENTION]` so nobody later cites it as a fact.

---

# 1. The Kill Filter — twelve tests

## K1 — The Latency Race Test
**Question:** does the profit go to whoever arrives first, rather than to whoever is right?

**FAIL if any of these is true:**
- The mechanism's PnL depends on ordering within a single block/slot relative to at least one other competitor.
- Reproducing it requires a measured slot/block delta of ≤1 against a professional counterparty.
- The proposal's remedy for losing is "better hardware / closer colocation / bigger tip".

**Evidence for why this threshold is right:**
- Latency races in equities are decided in **5–10 millionths of a second (microseconds)**, occur about **once per minute per symbol**, account for about **20% of trading volume**, and the **top 6 firms take over 80% of all race wins and losses**. Aquilina, Budish & O'Neill, *Quantifying the High-Frequency Trading "Arms Race"*, QJE 137(1), 2022 — https://academic.oup.com/qje/article/137/1/493/6368348 and https://ericbudish.org/wp-content/uploads/2022/02/Quantifying-the-High-Frequency-Trading-Arms-Race.pdf
- The race is a design property of continuous markets, not a skill gap you can close: Budish, Cramton & Shim, QJE 130(4), 2015 — https://academic.oup.com/qje/article/130/4/1547/1916146
- On-chain, the same structure holds. Solana MEV searchers "operate their own nodes or collaborate with high-staked validators to access the most current blockchain state", and the "competitive latency race among searchers... floods the network with duplicate transactions"; reverted transactions peaked at **75.7% of all non-vote transactions** (April 2024). Helius, *Solana MEV Report* — https://www.helius.dev/blog/solana-mev-report
- Speculative spam is now the dominant form of on-chain racing: on major rollups it "can at times consume **more than half of block gas**, even though only a small fraction of probes ultimately results in a trade", and competitive equilibrium **drives spammer profits to zero**. Wang, Saraf, Heimbach, Babel & Zhang, *Blockspace Under Pressure: An Analysis of Spam MEV on High-Throughput Blockchains*, arXiv:2604.00234 — https://arxiv.org/abs/2604.00234
- **Our own record:** H9 measured slot_delta median 2 / p99 5, **0/33 ever ≤1**, on optimal Frankfurt bare-metal, with tip size and submission path proven not to be levers — `docs/strategies/2026-06-01-h9-m0-latency-verdict.md`.

**Note:** vendor claims that ShredStream-style feeds deliver shreds "50–200 ms before standard gossip" come from infrastructure sellers, not measurement papers `[UNVERIFIED — vendor blog only: https://rpcfast.com/blog/solana-mev-infrastructure]`. Treat any latency-advantage number sold to you as marketing until you measure it yourself, which is exactly what H9's M0 gate did.

---

## K2 — The Capital Gate Test
**Question:** is the return produced by skill, or by having inventory, credit lines, and exclusive orderflow that we do not have?

**FAIL if any of these is true:**
- The strategy's per-unit edge is smaller than the operator's minimum viable trade cost, so it only works at industrial volume.
- Replicating it requires exchange inventory on both venues, a credit line, a market-maker rebate tier, or private orderflow.
- The observed winners are, by name, market-making firms rather than individuals.
- Doubling capital more than doubles expected profit (edge scales with size ⇒ it's a capital edge, not a skill edge).

**Evidence:**
- CEX-DEX arbitrage — the archetypal "obvious" on-chain edge — is a market-maker business. Over Aug 2023–Mar 2025, **$233.8M** was extracted across **7,203,560** arbitrages by **19** searchers; the **top three (Wintermute, SCP, Kayle) took ~73%**, rising to **~90% by Q1 2025**. Searchers vertically integrated with a builder retain only **10–20%** of revenue, transferring **80–90%** to the builder; SCP's **median profit per trade was $0.86**. Yang et al., *Measuring CEX-DEX Extracted Value and Searcher Profitability*, AFT 2025 — https://arxiv.org/html/2507.13023v1 and https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.AFT.2025.26
- Solana arbitrage economics are the same shape: **90.4 million successful arbitrage transactions** over a year for **$142.8M**, i.e. **$1.58 average profit per arbitrage**. https://www.helius.dev/blog/solana-mev-report
- A solo searcher's own account of this wall: winning a priority-gas auction on a "$1,000 opportunity" meant bidding **over $900 in gas** for $100 of profit while the runner-up **lost $50**; infrastructure ran **~$750/month** against **~$1,000 of capital**. *How I've built an unprofitable Crypto MEV Bot in Rust* (2024-09-18) — https://hotpath.rs/blog/rust-mev-bot
- **Our own record:** KOL copy-trading was found capital-bound, not a copyable signal (CLAUDE.md conclusion; memory `project_pumpfun_strategy_no_edge`).

---

## K3 — The Cost Floor Test (compute the floor *before* the backtest)
**Question:** does the round-trip cost floor exceed the raw edge, making the whole exercise arithmetic rather than research?

**Compute the floor first, on paper, in this exact form:**

```
floor_per_roundtrip =
      entry_venue_fee                       # e.g. pump.fun bonding-curve fee
    + exit_venue_fee
    + entry_slippage(size, liquidity_at_t)  # priced against the ACTUAL curve, not mid
    + exit_slippage(size, liquidity_at_exit)# exit size >> entry size ⇒ asymmetric
    + base_network_fee * n_signatures
    + priority_fee + tip                    # the auction you must win to land
    + (p_fail / (1 - p_fail)) * cost_of_failed_attempt   # reverted txs are paid for
    + spread_or_curve_asymmetry
```

**FAIL if:**
- `expected_gross_edge < 3 × floor_per_roundtrip` `[CONVENTION — margin of safety, not a literature number]`, **or**
- breakeven slippage `s*` (the slippage at which mean EV = 0) is **below the honest slippage estimate for the venue** — the project already fixes this bar at **`s* ≥ 20%`** for pump.fun-class instruments (`docs/strategies/2026-07-17-successor-hypotheses-prereg.md` §4), **or**
- the floor was not computed before the first line of backtest code was written.

**Evidence:**
- Costs, not signal, kill most on-chain "opportunities": a production arbitrage operator reported **25% of detected opportunities were instantly unprofitable because gas exceeded profit** and **4% were frontrun within seconds** — https://dev.to/chronocoders/the-arbitrage-bot-arms-race-what-we-learned-running-flasharb-in-production-10ij `[PRACTITIONER BLOG — self-reported, not audited]`
- Solana's fee stack: base fee **5,000 lamports per signature**, priority fee = `CU_price_microlamports × CU_limit / 1e6` — https://solana.com/docs/core/fees and https://www.helius.dev/docs/sending-transactions/priority-fees ; priority fees make up the large majority of real transaction cost in congestion, with a reported **median prioritization fee of 4,261 micro-lamports** on non-zero slots — https://www.helius.dev/blog/solana-fees-in-theory-and-practice `[figure is from a vendor engineering blog; date-sensitive, re-measure before use]`
- pump.fun venue fee: bonding-curve trades reportedly carry **1.25% total (0.95% protocol + 0.30% creator)**, with PumpSwap pool fees declining from 1.25% to 0.30% as market cap rises, and a **0.015 SOL** graduation fee. Official page: https://pump.fun/docs/fees ; program docs: https://github.com/pump-fun/pump-public-docs `[SECONDARY SOURCE — the official fee tier table is published as an image (fees.png) and could not be read as text; the percentages above come from https://cryptoslate.com/decentralized-exchanges/pump-fun-review/ and https://froglabs.io/blog/pump-fun-fees-explained/ . Re-verify against the on-chain fee program before using in any EV model.]`
- **Round-trip implication:** at ~1.25% per side, a pump.fun round trip starts **~2.5% in the hole before slippage, priority fee, or a single failed transaction**. Our own falsification went further: the offline edge backtest was **−14.5% mean at ZERO fees** — a no-edge problem, so the cost floor was never even the binding constraint.
- **Our own record:** H-INTENT-1's PoC returned mean_net **−3.15×10¹⁴ wei — pure gas, zero captured surplus** (`docs/strategies/2026-07-01-cow-solver-gate-verdict.md`). That result was obtainable on paper from the floor arithmetic.

---

## K4 — The Power-Law / Winner-Concentration Test
**Question:** is this a market where a handful of participants take nearly everything, and can we state a structural reason we would be among them?

**FAIL if:**
- Published measurement shows the **top 3 participants capturing ≥70%** of the mechanism's profit, **and** we cannot name a structural advantage (not "we'll be smarter") placing us in the top decile.
- The mechanism's median participant loses money while the mean is positive (a distribution whose mean is carried by a right tail we have no claim on).

**Evidence:**
- CEX-DEX arbitrage: **top 3 = ~73%, rising to ~90%** — https://arxiv.org/html/2507.13023v1
- Non-atomic arbitrage: **eleven contracts accounted for 80%** of $132B of non-atomic arbitrage volume (Sept 2022–Oct 2023), per the same literature summary — https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.AFT.2025.26
- Block building: two builders produce **85–90% of Ethereum blocks**; Titan + Beaverbuild reported at a combined **87.7% by September 2024** — *Order Flow Exclusivity and Value Extraction Mechanisms: An Analysis of Ethereum Builder Centralization*, arXiv — https://arxiv.org/html/2605.04471 `[the 87.7% figure came via search summary of this paper; verify against the paper body before quoting]`
- Equity latency races: **top 6 firms > 80% of race wins/losses** — https://academic.oup.com/qje/article/137/1/493/6368348
- Total measured Ethereum extractable value was **$540.54M over 32 months split across 11,289 addresses** — Qin, Zhou & Gervais, *Quantifying Blockchain Extractable Value: How dark is the forest?*, IEEE S&P 2022 — https://berkeley-defi.github.io/assets/material/Quantifying%20Blockchain%20Abstractable%20Value.pdf
- Retail-side concentration: even in pump.fun's *best-ever* month (April 2026, 73.3% of wallets profitable), only **5.4% of wallets made more than $1,000**, while **65.1% made between $1 and $500** — CoinGecko — https://www.coingecko.com/research/publications/pump-fun-traders-are-making-a-comeback

---

## K5 — The Counterparty Test (adverse selection)
**Question:** who is on the other side of every fill, and why do they keep losing to us?

**FAIL if:**
- We cannot name the counterparty and state, in one sentence, why they are structurally willing to lose.
- The counterparty is a professional market maker, an arbitrage bot, or a validator-integrated extractor.
- The answer is "an uninformed human whose transaction we saw first" — that is front-running, and it is out of scope per the project's own standing constraint (`prereg §3.2`: no bundling, wash trading, coordinated sniping, spoofed socials, or coordinated launches).
- The mechanism requires *providing* liquidity or quotes without an information advantage.

**Evidence:**
- Passive liquidity provision loses systematically to better-informed arbitrageurs — this is *loss-versus-rebalancing* (LVR), with a closed-form "Black–Scholes for AMMs". Milionis, Moallemi, Roughgarden & Zhang, *Automated Market Making and Loss-Versus-Rebalancing* — https://arxiv.org/abs/2208.06046 ; plain-language version https://a16zcrypto.com/posts/article/lvr-quantifying-the-cost-of-providing-liquidity-to-automated-market-makers/
- Empirically, **49.5% of Uniswap v3 liquidity providers had negative returns**, with total impermanent loss of **$260.1M against $199.3M of fees** over May–Sept 2021 across 17 pools (43% of TVL) — Loesch et al., *Impermanent Loss in Uniswap v3* — https://arxiv.org/abs/2111.09192
- On-chain, intent is public before it executes, which is precisely the adverse-selection problem: "all these actions look the same in the public mempool", and market makers measure toxicity "over periods from a few microseconds up to 10 minutes" — Multicoin Capital, *Adverse Selection Rules Everything Around Me* (2026-02-17) — https://multicoin.capital/2026/02/17/adverse-selection-rules-everything-around-me/
- Solana sandwiching is industrialized: a measurement study of Jito found **over 500K sandwiching instances and over $7.7M in victim losses** in roughly four months of early 2025. Gerzon, Weintraub, In, Mislove & Nita-Rotaru, ACM IMC 2025 — https://dl.acm.org/doi/10.1145/3730567.3764493 (PDF: https://cnitarot.github.io/papers/imc26_solana.pdf) `[numbers taken from the published abstract via search; the ACM page returned 403 to direct fetch]`
- Order-flow toxicity as a concept and its cost to liquidity providers: https://www.coinapi.io/learn/glossary/order-flow-toxicity

---

## K6 — The "Measured, Not Asserted" Test
**Question:** has the mechanism been *observed* in our own data, or only asserted by a blog, a vendor, or an LLM?

**FAIL if:**
- The mechanism's existence rests on a claim we did not measure ourselves.
- The proposal cites a tool/model's *capability* rather than its *measured performance on our data*.
- No pre-computable observation count `N` exists at which the mechanism would be visible.

**Evidence that asserted mechanisms routinely evaporate under ablation:**
- Removing the language model from three popular "LLM for time-series forecasting" methods — or replacing it with a basic attention layer — **did not degrade forecasting performance, and in most cases improved it**, at up to three orders of magnitude less compute. Tan et al., *Are Language Models Actually Useful for Time Series Forecasting?*, NeurIPS 2024 — https://arxiv.org/abs/2406.16964
- Claim-versus-measurement disputes are routine in this space: Solidus Labs' widely repeated "98%" pump.fun figure actually measures tokens falling below $1,000 liquidity, not proven fraud, and was publicly disputed by the platform — https://www.coindesk.com/business/2025/05/07/98-of-tokens-on-pump-fun-have-been-rug-pulls-or-an-act-of-fraud-new-report-says
- **Our own record:** Kronos was a foundation-model *claim*; it was $0-gated at N=1500 and failed decisively (`docs/strategies/2026-05-17-kronos-gate-verdict.md`).

---

## K7 — The Multiplicity & Power Test (backtest integrity, part 1)
**Question:** how many things did we try, and is the sample large enough that the winner isn't just the luckiest of them?

**FAIL if any of these is true:**
- The number of independent configurations tried is undocumented.
- Configurations tried exceed the **minimum backtest length** rule: with only **five years of data, no more than ~45 independent model configurations** may be tried, or you are "almost guaranteed" an in-sample annualized Sharpe of 1 with an **expected out-of-sample Sharpe of zero**. Bailey, Borwein, López de Prado & Zhu, *Pseudo-Mathematics and Financial Charlatanism*, Notices of the AMS, May 2014 — https://www.ams.org/notices/201405/rnoti-p458.pdf
- A Sharpe ratio is reported without the **Deflated Sharpe Ratio** correction for selection bias, sample length, skew and kurtosis. Bailey & López de Prado, 2014 — https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551 ; overview https://en.wikipedia.org/wiki/Deflated_Sharpe_ratio
- A "new factor" claim rests on a t-statistic below **3.0**. Harvey, Liu & Zhu, *…and the Cross-Section of Expected Returns*, RFS 29(1), 2016 — https://academic.oup.com/rfs/article/29/1/5/1843824 (NBER PDF: https://www.nber.org/system/files/working_papers/w20592/w20592.pdf)
- The family of hypotheses is not corrected for multiple comparisons (project convention: **Benjamini–Hochberg FDR at q = 0.05**, per prereg §7).
- The trade count is below the power requirement below.

**Required N (computed, one-sided α = 0.05, power 0.80, one-sample t-test on per-trade EV):**

| Per-trade edge δ (in units of per-trade SD σ) | Trades required |
|---|---|
| δ = 0.05σ | ≈ 2,473 |
| δ = 0.10σ | ≈ 618 |
| δ = 0.20σ | ≈ 155 |
| δ = 0.0667σ (δ=0.1 with σ=1.5) | ≈ 1,390 |

`n = ((z_α + z_β)·σ/δ)² = ((1.645 + 0.842)·σ/δ)²` — this is arithmetic from the standard power formula, not a citation. **Reference point: the live scalper closed 66 trades** (`docs/research/2026-07-25-scalper-postmortem.md`). Sixty-six trades cannot detect any realistic edge — but they were more than enough to lose $24.85. *Underpowered to prove, fully powered to bleed* is the standing asymmetry.

- Adaptive search produces significant-looking backtests **even when the true process has zero predictability**: Nikolopoulos, *Spurious Predictability in Financial Machine Learning*, arXiv:2604.15531 (2026-04-16) — https://arxiv.org/abs/2604.15531
- Crypto-specific treatment of the same problem: Liu et al., *Deep Reinforcement Learning for Cryptocurrency Trading: Practical Approach to Address Backtest Overfitting*, arXiv:2209.05559 — https://arxiv.org/abs/2209.05559
- **Our own record:** H-TRENCH-EARLY's champion showed validate EV **+0.0335** and holdout EV **−0.6594**; nested walk-forward pooled out-of-fold EV **−0.6775, 95% CI [−0.8112, −0.5113]**. The validate edge was **selection noise** (prereg §1).

---

## K8 — The Dataset Integrity Test (backtest integrity, part 2: survivorship & look-ahead)
**Question:** is every asset that *could* have been selected in the dataset, and was every feature actually knowable at decision time?

**FAIL if:**
- Dead, delisted, zero-liquidity or rugged assets are absent from the candidate universe.
- Any feature is measured at a time later than the decision, or at an *uncontrolled* age (the classic silent version: reading a holder statistic "at first sight" when first-sight age varies across rows).
- Labels use information from after the exit decision.
- The test window spans a single market regime.

**Evidence:**
- **53.2%** of all cryptocurrencies listed on GeckoTerminal are classified as dead; **~11.56 million tokens failed in 2025 alone (86.3% of all 2021–2025 failures)** — CoinGecko, *Dead coins: How many cryptocurrencies have failed?* — https://www.coingecko.com/research/publications/how-many-cryptocurrencies-failed ; coverage: https://www.coindesk.com/markets/2026/01/14/more-than-half-of-all-crypto-tokens-have-failed-and-most-died-in-2025
- **98.6% of 7M+ pump.fun tokens studied (Jan 2024 – Mar 2025) fell below $1,000 in liquidity**; only ~97,000 (**~1.4%**) held ≥$1,000 — Solidus Labs — https://www.soliduslabs.com/reports/solana-rug-pulls-pump-dumps-crypto-compliance (disputed framing: https://www.coindesk.com/business/2025/05/07/98-of-tokens-on-pump-fun-have-been-rug-pulls-or-an-act-of-fraud-new-report-says)
- A backtest run only on assets that still trade "systematically overestimate[s] returns by ignoring the hundreds of delisted, dead, and near-zero assets" — https://stratbase.ai/en/blog/survivorship-bias-crypto `[practitioner explainer, not peer-reviewed — cited for the definition, not for a number]`
- **Our own record:** the project already hit the uncontrolled-age version of look-ahead and had to build fixed-age (5m/15m) second-pass enrichment specifically so `fresh_wallet_rate` and `creator_balance_rate` are read at a controlled age rather than at random first sight (prereg §6.4).

---

## K9 — The Execution Realism Test  ← *the one that cost us real money*
**Question:** could the fills in the backtest have physically happened, given how fast the price moves and how slowly we observe it?

This test exists because the project's most expensive failure was **not a signal bug**. A **−30% stop realized at a median −76%**, because exits were priced off **1-minute klines on a 30-second poll** while pump.fun rugs collapse **inside a single candle** (`docs/research/2026-07-25-scalper-postmortem.md`). The signal was never the problem; the execution model was fiction.

**An offline test is untrusted unless it models ALL SIX of the following. Missing any one = FAIL.**

1. **Observation cadence vs. move speed.** State the poll interval `Δ_poll` and the price-source granularity `Δ_bar`. **FAIL if `Δ_poll + Δ_bar ≥ t_stop`**, where `t_stop` is the empirically measured p10 time for the asset to traverse the full stop distance. If a token can fall 30% in 8 seconds, a 30s poll on 1m bars cannot implement a 30% stop — it implements "sell at whatever price exists a minute later".
2. **Intrabar path.** Never assume the favorable ordering. Default OHLC backtests assume price moved Open→High→Low→Close, which silently resolves same-bar stop-vs-target ambiguity in your favor — https://www.tradingview.com/support/solutions/43000669285-what-is-bar-magnifier-backtesting-mode/ and https://medium.com/@kojott/why-your-trading-backtests-might-lying-to-you-the-intrabar-accuracy-problem-68f8b7decdb3 . **FAIL if the engine cannot state which of stop or target it assumed hit first, and why.**
3. **Fill price against real liquidity, at exit size.** Price the exit against the actual curve/book depth at the exit size — for pump.fun, the bonding-curve `xy=k` virtual reserves — not the mid or the close. Entry and exit slippage are asymmetric (small in, large out). This is already the project's §4.3 requirement.
4. **Quote staleness / decision-to-landing latency.** The decision uses state at `t`; the transaction lands at `t + Δ_land`. **`Δ_land` must be a measured distribution (p50 and p99) from our own submissions, not an assumption.** H9 exists as proof this matters.
5. **Failed and reverted attempts are paid for.** Include `p_fail` and the cost of each failure. Reverted transactions peaked at **75.7% of all non-vote Solana transactions** — https://www.helius.dev/blog/solana-mev-report
6. **Calibration against reality before trust.** Replay the execution model against ≥30 real fills and report the distribution of `|modeled_exit_price − realized_exit_price|`. **FAIL if the median absolute error exceeds 10% of position value** `[CONVENTION — set at the level that would have caught the −30%/−76% bug on the first day; our observed error was ~46 percentage points]`.

**Additional FAIL condition:** any strategy whose survival depends on a stop-loss executing at its nominal level in an asset class where gap-to-zero is the modal outcome. In a universe where **98.6% of tokens fall below $1,000 liquidity** (K8), a stop is a *hope*, not a risk control.

---

## K10 — The Public-Alpha Decay Test
**Question:** is the signal public, and if so, has the backtest been haircut for the decay that publication causes?

**FAIL if:**
- The signal is derived entirely from a public API/dashboard that thousands of bots poll (GMGN trending, Dexscreener, public Jito feeds, CoinGecko lists) **and** the backtest applies no decay haircut.
- The edge does not survive a **58% haircut** to its measured return.

**Evidence:**
- Across **97** published cross-sectional predictors, portfolio returns were **26% lower out-of-sample and 58% lower post-publication** — i.e. roughly **32 percentage points of decay attributable to publication itself**. McLean & Pontiff, *Does Academic Research Destroy Stock Return Predictability?*, Journal of Finance 71(1), 2016 — https://onlinelibrary.wiley.com/doi/abs/10.1111/jofi.12365 (working paper: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2156623)
- Practitioner confirmation from the on-chain side: "any profitable tweak I've found quickly disappeared when the competition caught up... established MEV bots are highly territorial predators — once they detect competition they reduce their profit margins to get rid of it" — https://hotpath.rs/blog/rust-mev-bot
- Copy-trading is the extreme case: followers take **more risk, trade more, and perform worse**, with adverse effects strongest among those who previously excelled — https://www.nature.com/articles/s41598-023-49648-3 ; https://www.sciencedirect.com/science/article/pii/S2214804322000234 `[a widely circulated claim that eToro copy-trading underperformed the S&P 500 by 3.52% traces to an unrefereed thesis and is UNVERIFIED — do not cite it]`

---

## K11 — The Falsified-Class Test
**Question:** is this a re-run of something we already killed, wearing a new noun?

**FAIL if** the hypothesis maps onto any already-falsified class **without naming a specific, mechanical difference** and stating why the prior falsification does not apply:

| Falsified class | Killed by | Artifact |
|---|---|---|
| Latency-bound atomic arbitrage | M0 latency gate: slot_delta median 2, p99 5, 0/33 ≤1 | `docs/strategies/2026-06-01-h9-m0-latency-verdict.md` |
| ML/foundation-model price signal | $0 gate at N=1500 | `docs/strategies/2026-05-17-kronos-gate-verdict.md` |
| Intent-MEV / solver surplus | $0 PoC, N=10, mean_net −3.15e14 wei | `docs/strategies/2026-07-01-cow-solver-gate-verdict.md` |
| pump.fun entry — completed stage | offline backtest −14.5% at ZERO fees | memory `project_pumpfun_strategy_no_edge` |
| pump.fun entry — on-curve/early stage | holdout EV −0.6594; live scalper −$24.85 / 66 trades / −$0.38 EV | prereg §1; `docs/research/2026-07-25-scalper-postmortem.md` |
| KOL copy-trading | capital-bound, not a copyable signal | CLAUDE.md CONCLUSION |
| Rug-classifier as a product | $0 test, ~27% recall, no decay signal | memory `project_mechanism_hunt_and_m21_fail` |

**"A faster box is not a new mechanism"** (H9 verdict). Neither is a bigger model, a new data vendor, or a different launchpad.

---

## K12 — The Pre-Commitment Test
**Question:** is the kill rule written down, with one threshold and one evaluation, *before* anyone looks at the outcome?

**FAIL if:**
- There is no frozen pre-registration naming: population, feature and exact source field, direction, the single threshold, the test statistic, the minimum N, the cost bar, and the explicit kill condition.
- The evaluation dataset has already been inspected (data reuse / burned window — prereg §2).
- The plan allows re-running a failed hypothesis with a tweaked threshold.
- Any capital is contemplated before a PASS. **A PASS is a statistical result, not authorization** (prereg §9).

**Evidence:** this is exactly the discipline whose absence produced the project's only capital loss. The scalper "was traded *before* the $0 gate returned, and it lost", and **"every dollar past the designed endpoint came from overriding the bot's own stop rule"** — the bankroll floor was edited $35→$10→$3 across three cleared halts (`docs/research/2026-07-25-scalper-postmortem.md`, CLAUDE.md H-SCALPER-LIVE). A kill rule that can be edited mid-flight is not a kill rule.

---

# 2. Base rates — what fraction actually make money, and how concentrated are the winners

### 2.1 Retail traders, generally

| Population | Result | Source |
|---|---|---|
| Brazilian equity-futures day traders who persisted >300 days (2013–2015 cohort) | **97% lost money**; only **1.1%** earned more than the Brazilian minimum wage; only **0.5%** more than a bank teller's starting salary; best performer earned $310/day at high risk; **no evidence of learning with experience** | Chague, De-Losso & Giovannetti, *Day Trading for a Living?* — https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3423101 (PDF: https://ebicapital.nl/wp-content/uploads/2022/05/day-trading.pdf) |
| Taiwanese day traders, 1992–2006 | **<1% predictably earn profits**; ~**1.6%** profitable in the average year; **80% quit within 2 years**; unprofitable traders keep trading after a decade of losses | Barber, Lee, Liu & Odean, *Do Day Traders Rationally Learn About Their Ability?* — https://faculty.haas.berkeley.edu/odean/papers/Day%20Traders/Day%20Trading%20and%20Learning%20110217.pdf |
| EU retail CFD accounts | **74–89% lose money**, average loss €1,600–€29,000 per client | ESMA product intervention — https://www.esma.europa.eu/press-news/esma-news/esma-agrees-prohibit-binary-options-and-restrict-cfds-protect-retail-investors |

### 2.2 Crypto specifically

| Population | Result | Source |
|---|---|---|
| Retail crypto-exchange app users, 95 countries, 2015–2022 | **73–81% lost money** on their investments; smaller users bought as prices rose while the largest holders sold | BIS Working Paper 1049, *Crypto trading and Bitcoin prices* — https://www.bis.org/publ/work1049.htm (PDF: https://www.bis.org/publ/work1049.pdf); see also BIS Bulletin 69 — https://www.bis.org/publ/bisbull69.htm |
| pump.fun wallets, monthly realized PnL | Profitable share stayed **below 50% for most months from April 2024**, bottoming at **30.1% in June 2025**; recovered to **56.8% (Feb 2026) → 70.0% (Mar) → 73.3% (Apr 2026)** — attributed to unprofitable traders *exiting the platform*, i.e. survivorship in the population itself | CoinGecko — https://www.coingecko.com/research/publications/pump-fun-traders-are-making-a-comeback |
| pump.fun wallets in its **best** month (April 2026, ~3.14M active wallets) | **65.1%** made $1–500 · **2.8%** made $500–1,000 · **5.4%** made >$1,000 · **25%** lost $1–500 · **0.8%** lost >$1,000. Methodology note: realized PnL only, **no filtering of bots or wash trading**, no unrealized bagholder losses | CoinGecko (as above) |
| pump.fun tokens, Jan 2024 – Mar 2025 (7M+ tokens, ≥5 trades each) | **98.6% fell below $1,000 liquidity**; ~**1.4%** survived above it | Solidus Labs — https://www.soliduslabs.com/reports/solana-rug-pulls-pump-dumps-crypto-compliance |
| All tokens listed on GeckoTerminal | **53.2% dead**; **11.56M died in 2025** = 86.3% of all 2021–2025 failures | CoinGecko — https://www.coingecko.com/research/publications/how-many-cryptocurrencies-failed |
| Uniswap v3 LPs (17 pools, 43% of TVL, May–Sept 2021) | **49.5% had negative returns**; **$260.1M** IL vs **$199.3M** fees | https://arxiv.org/abs/2111.09192 |

### 2.3 The professional side — how concentrated the winners are

| Mechanism | Concentration | Source |
|---|---|---|
| CEX-DEX arbitrage, Aug 2023–Mar 2025 | **19 searchers**, $233.8M, 7.2M arbitrages. **Top 3 ≈ 73%**, → **~90% by Q1 2025**. Builder-integrated searchers keep **10–20%** of revenue. **SCP median profit/trade = $0.86** | https://arxiv.org/html/2507.13023v1 |
| Solana arbitrage (1 year) | 90.4M successful arbs, $142.8M, **average $1.58 per arbitrage**; largest single $3.7M | https://www.helius.dev/blog/solana-mev-report |
| Solana sandwiching | **~half of all Solana sandwich attacks attributed to a single program** (Vpe/DeezNode), 1.55M sandwich txs in 30 days for 65,880 SOL (~$13.43M) | https://www.helius.dev/blog/solana-mev-report |
| Ethereum block building | **2 builders = 85–90% of blocks** | https://arxiv.org/html/2605.04471 |
| Equity latency races | **top 6 firms > 80%** of race wins/losses | https://academic.oup.com/qje/article/137/1/493/6368348 |
| All measured Ethereum BEV, 32 months | **$540.54M across 11,289 addresses** — mean $47.9k/address, but the distribution is dominated by a tail (largest single instance $4.1M) | https://berkeley-defi.github.io/assets/material/Quantifying%20Blockchain%20Abstractable%20Value.pdf |

**Honest gap:** I could not find a peer-reviewed measurement giving the **Gini coefficient or top-1%-share of profit across Solana memecoin trader wallets**. Search returned only marketing and copy-trading content. `[UNVERIFIED — no reliable figure found. The CoinGecko wallet-bucket distribution above is the closest defensible proxy, and it is realized-PnL only with bots unfiltered.]`

**The synthesis for our purposes:** in every population measured — equities day trading, CFDs, retail crypto, memecoin launchpads, DEX liquidity provision, and professional MEV — the outcome distribution is the same shape. A large majority loses, a thin tail takes almost everything, and the tail is populated by participants with structural advantages (capital, colocation, exclusive orderflow, integration with the block producer) rather than better ideas. **Our seat in that distribution is the retail seat unless we can name the structural advantage that moves it.**

---

# 3. The five most common ways a plausible-sounding on-chain edge turns out to be fake

### F1 — The Gross-Edge Illusion (the cost floor was never computed)
The strategy "works" on mid prices and stops working the instant fees, gas, tips, price impact and failed attempts are subtracted.
- **Documented example (ours):** H-INTENT-1's CoW solver PoC returned mean_net **−3.15×10¹⁴ wei — pure gas, zero captured surplus** — `docs/strategies/2026-07-01-cow-solver-gate-verdict.md`.
- **Documented example (external):** a production arb operator found **25% of detected opportunities were unprofitable on gas alone** — https://dev.to/chronocoders/the-arbitrage-bot-arms-race-what-we-learned-running-flasharb-in-production-10ij
- **Tell:** any pitch that quotes a spread or a multiple without a per-round-trip cost line.

### F2 — The Latency Race in Disguise
The idea is described as an information or classification edge, but the profit actually goes to whoever lands first. Once you measure, you discover you are competing with firms whose entire business is arriving first.
- **Documented example (ours):** H9 — optimal Frankfurt bare-metal, **slot_delta median 2, p99 5, 0/33 ever ≤1**; tips and submission path were not levers — `docs/strategies/2026-06-01-h9-m0-latency-verdict.md`.
- **Documented example (external):** the equity latency race resolves in **5–10 microseconds** with the **top 6 firms taking >80%** — https://academic.oup.com/qje/article/137/1/493/6368348 ; on-chain, speculative spam probes can consume **>half of block gas** with equilibrium profit **driven to zero** — https://arxiv.org/abs/2604.00234
- **Tell:** "we just need a faster node / closer server / higher tip."

### F3 — Execution Fiction (fills that could not have happened)
The signal may even be real; the backtest's *fills* are not. Price sources too coarse, poll intervals too slow, stops assumed to execute at their nominal level, favorable intrabar ordering assumed, reverted transactions ignored.
- **Documented example (ours, with real money):** a **−30% stop realized at a median −76%** because exits priced off 1-minute klines on a 30-second poll while rugs collapse inside one candle — `docs/research/2026-07-25-scalper-postmortem.md`. This is the single most expensive lesson in the repo and it was a *modeling* error, not a *signal* error.
- **Documented example (external):** the default OHLC backtest assumption (Open→High→Low→Close) silently resolves same-bar stop-versus-target ambiguity optimistically — https://www.tradingview.com/support/solutions/43000669285-what-is-bar-magnifier-backtesting-mode/
- **Tell:** the backtest cannot answer "what was the *observed* p99 latency from decision to landing, and what depth did the exit price against?"

### F4 — The Selection Artifact (you found the luckiest configuration, not an edge)
Enough configurations tried against a finite sample guarantees an impressive in-sample result with zero true skill.
- **Documented example (ours):** H-TRENCH-EARLY's champion — validate EV **+0.0335**, holdout EV **−0.6594**, pooled out-of-fold **−0.6775 [−0.8112, −0.5113]** — "the validate edge was **selection noise**, not signal" (prereg §1).
- **Documented example (external):** with **five years of data, trying more than ~45 configurations** makes an in-sample Sharpe of 1 with an expected out-of-sample Sharpe of **zero** nearly certain — https://www.ams.org/notices/201405/rnoti-p458.pdf ; and adaptive specification search produces significant walk-forward evidence **under zero-predictability nulls** — https://arxiv.org/abs/2604.15531
- **Compounding version:** the dataset itself is survivorship-shaped — **53.2% of listed tokens are dead** and **98.6% of pump.fun tokens fell below $1k liquidity**, so any universe built from "tokens with usable history" is pre-selected for success — https://www.coingecko.com/research/publications/how-many-cryptocurrencies-failed
- **Tell:** nobody can say how many configurations were tried, or the evaluation window had already been looked at.

### F5 — Counterparty Misattribution (you measured someone else's business and called it a signal)
The observed profits are real, but they belong to a participant whose *mechanism* is not available to you — a launch manufacturer, a whale with size, a validator-integrated extractor, or a market maker with inventory. Copying the footprint copies the losses, not the profits.
- **Documented example (ours):** the MEMEDb 8.7× win was forensically a **COORDINATED launch** — a 3-second sniper swarm, a wash bot-farm, and a creator dump at 14 seconds. The reliable PnL belonged to the **manufacturers**, so the "organic tape" feature was withdrawn and manipulation strategies were placed permanently out of scope — `docs/strategies/2026-07-15-memedb-win-postmortem.md`, prereg §3.2.
- **Documented example (ours):** KOL copy-trading — capital-bound, not a copyable signal (CLAUDE.md CONCLUSION).
- **Documented example (external):** CEX-DEX arbitrage profits belong to firms that are simultaneously CEX market makers and builder-integrated, keeping only **10–20%** of gross while paying **80–90%** to their own builder — https://arxiv.org/html/2507.13023v1 ; and copy-trading followers systematically take more risk and perform worse — https://www.nature.com/articles/s41598-023-49648-3
- **Tell:** the evidence for the edge is a *wallet's* PnL rather than a *mechanism's* economics.

---

# 4. Falsifiability standard — what earns $0-gate effort, and what is discarded on sight

A hypothesis is worth spending gate effort on **only if all eight statements below are true**. This is a checklist anyone can run in under five minutes without reading the rest of this document.

### The eight gates

**G1 — One-sentence mechanism.**
Written as: *"<counterparty> systematically gives up <value> because <structural reason they cannot avoid it>, and we can capture it by <action>."*
❌ **DISCARD** if it cannot be written in that form, or if the reason is "they're dumb" / "it's early" / "the market is inefficient".

**G2 — Named counterparty with a named reason to lose.**
❌ **DISCARD** if the counterparty is a professional market maker, an arb bot, or a validator-integrated extractor. ❌ **DISCARD** if the answer requires acting on another user's visible pending intent (out of scope, prereg §3.2).

**G3 — Not a falsified class.**
❌ **DISCARD** unless it names a *mechanical* difference from every row of the K11 table, and states why that prior falsification does not transfer. "Bigger model / faster box / different launchpad" is not a difference.

**G4 — Survives back-of-envelope cost arithmetic, computed before any code.**
Write the K3 floor equation with real venue numbers. ❌ **DISCARD** if `expected_gross_edge < 3 × floor`. For pump.fun-class venues, ❌ **DISCARD** if breakeven slippage `s* < 20%`.

**G5 — Does not require winning a race.**
❌ **DISCARD** if profit depends on beating a specific competitor within a block/slot, or if the mitigation for losing is more hardware or a higher tip.

**G6 — Works at our actual capital, and does not scale with inventory.**
State the operator's capital and per-trade size explicitly. ❌ **DISCARD** if the per-unit edge is below our minimum viable trade cost, or if the edge requires exchange inventory, credit, rebate tiers or exclusive orderflow. Sanity check against the measured reality that the median professional CEX-DEX arb earns **$0.86/trade** and the average Solana arb earns **$1.58**.

**G7 — Testable at $0, with a pre-computable N and a specified execution model.**
State: the data source (already collected, or collectible without capital), the observation count `N` at which the test has 80% power for the claimed effect size (use the K7 table), **and** the six execution-realism elements of K9 — especially `Δ_poll`, `Δ_bar`, `Δ_land`, and the depth model used to price exits.
❌ **DISCARD** if the test needs live capital to produce its first evidence. ❌ **DISCARD** if the required N cannot be reached within a stated timeframe.

**G8 — Carries its own kill rule, written before the read.**
State the single number that, if observed, ends the hypothesis — e.g. *"holdout mean-EV 95% CI lower bound ≤ 0 at 20% slippage ⇒ DEAD"*. State the family size and the multiple-comparison correction (BH-FDR q=0.05). State that the evaluation happens **exactly once** and will not be re-run with a tweaked threshold.
❌ **DISCARD** if the proposer cannot name, in advance, the observation that would make them abandon it. **An idea without a pre-committed number that kills it is not a hypothesis — it is a wish, and it costs money.**

### Decision table

| Condition | Verdict |
|---|---|
| Any of G1, G2, G3, G5, G6 fails | **DISCARD IMMEDIATELY** — no gate, no code, no further discussion |
| G4 fails | **DISCARD** — the arithmetic already answered it |
| G7 or G8 fails but G1–G6 pass | **NOT YET A HYPOTHESIS** — return to the proposer to specify N, the execution model, and the kill number |
| All eight pass | **ELIGIBLE for a frozen pre-registration** and $0-gate engineering |
| Frozen pre-registration returns PASS | **A STATISTICAL RESULT ONLY** — not authorization. Capital requires a separate, explicit operator decision with pre-registered size and stop (prereg §9) |

### Three standing rules that override any council enthusiasm

1. **No capital before a PASS, and a PASS is not authorization.** The one hypothesis funded before its gate returned (H-SCALPER-LIVE) is also the only one that cost real money: **66 trades, −$24.85, 33% win rate, −$0.38 EV/trade**.
2. **A kill rule that can be edited mid-flight is not a kill rule.** Every dollar past the scalper's designed endpoint came from overriding its own halt — the bankroll floor was edited **$35 → $10 → $3** across three cleared halts.
3. **Underpowered to prove, fully powered to bleed.** A live test small enough to be "cheap" is always too small to establish an edge, and always large enough to lose the money. If N for 80% power is 348 trades and the budget allows 66, the correct answer is not "run a smaller version" — it is "do not run it".

---

## Appendix — source list

**Market microstructure / latency**
- Budish, Cramton & Shim (2015), QJE 130(4) — https://academic.oup.com/qje/article/130/4/1547/1916146
- Aquilina, Budish & O'Neill (2022), QJE 137(1) — https://academic.oup.com/qje/article/137/1/493/6368348 · PDF https://ericbudish.org/wp-content/uploads/2022/02/Quantifying-the-High-Frequency-Trading-Arms-Race.pdf

**MEV measurement & concentration**
- Yang et al. (2025), *Measuring CEX-DEX Extracted Value and Searcher Profitability*, AFT — https://arxiv.org/html/2507.13023v1 · https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.AFT.2025.26
- Qin, Zhou & Gervais (2022), IEEE S&P — https://berkeley-defi.github.io/assets/material/Quantifying%20Blockchain%20Abstractable%20Value.pdf
- Wang, Saraf, Heimbach, Babel & Zhang (2026), *Blockspace Under Pressure* — https://arxiv.org/abs/2604.00234
- Gerzon, Weintraub, In, Mislove & Nita-Rotaru (2025), ACM IMC — https://dl.acm.org/doi/10.1145/3730567.3764493 · PDF https://cnitarot.github.io/papers/imc26_solana.pdf
- *Order Flow Exclusivity and… Ethereum Builder Centralization* — https://arxiv.org/html/2605.04471
- Helius, *Solana MEV Report* — https://www.helius.dev/blog/solana-mev-report

**Adverse selection / liquidity provision**
- Milionis, Moallemi, Roughgarden & Zhang, *AMM and Loss-Versus-Rebalancing* — https://arxiv.org/abs/2208.06046 · https://a16zcrypto.com/posts/article/lvr-quantifying-the-cost-of-providing-liquidity-to-automated-market-makers/
- Loesch et al., *Impermanent Loss in Uniswap v3* — https://arxiv.org/abs/2111.09192
- Multicoin Capital (2026), *Adverse Selection Rules Everything Around Me* — https://multicoin.capital/2026/02/17/adverse-selection-rules-everything-around-me/

**Backtest integrity**
- Bailey, Borwein, López de Prado & Zhu (2014), Notices of the AMS — https://www.ams.org/notices/201405/rnoti-p458.pdf
- Bailey & López de Prado (2014), *The Deflated Sharpe Ratio* — https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551
- Harvey, Liu & Zhu (2016), RFS 29(1) — https://academic.oup.com/rfs/article/29/1/5/1843824
- McLean & Pontiff (2016), Journal of Finance 71(1) — https://onlinelibrary.wiley.com/doi/abs/10.1111/jofi.12365
- Nikolopoulos (2026), *Spurious Predictability in Financial Machine Learning* — https://arxiv.org/abs/2604.15531
- Liu et al. (2022), *DRL for Cryptocurrency Trading: Addressing Backtest Overfitting* — https://arxiv.org/abs/2209.05559
- Tan et al. (2024), *Are Language Models Actually Useful for Time Series Forecasting?*, NeurIPS — https://arxiv.org/abs/2406.16964

**Base rates**
- Chague, De-Losso & Giovannetti, *Day Trading for a Living?* — https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3423101
- Barber, Lee, Liu & Odean, *Do Day Traders Rationally Learn About Their Ability?* — https://faculty.haas.berkeley.edu/odean/papers/Day%20Traders/Day%20Trading%20and%20Learning%20110217.pdf
- BIS WP1049 — https://www.bis.org/publ/work1049.htm · BIS Bulletin 69 — https://www.bis.org/publ/bisbull69.htm
- ESMA CFD intervention — https://www.esma.europa.eu/press-news/esma-news/esma-agrees-prohibit-binary-options-and-restrict-cfds-protect-retail-investors
- CoinGecko, *Pump.fun Traders Are Making a Comeback* — https://www.coingecko.com/research/publications/pump-fun-traders-are-making-a-comeback
- CoinGecko, *Dead coins* — https://www.coingecko.com/research/publications/how-many-cryptocurrencies-failed
- Solidus Labs — https://www.soliduslabs.com/reports/solana-rug-pulls-pump-dumps-crypto-compliance · dispute: https://www.coindesk.com/business/2025/05/07/98-of-tokens-on-pump-fun-have-been-rug-pulls-or-an-act-of-fraud-new-report-says

**Practitioner post-mortems**
- *How I've built an unprofitable Crypto MEV Bot in Rust* (2024-09-18) — https://hotpath.rs/blog/rust-mev-bot
- *The Arbitrage Bot Arms Race: What We Learned Running FlashArb in Production* — https://dev.to/chronocoders/the-arbitrage-bot-arms-race-what-we-learned-running-flasharb-in-production-10ij

**Venue costs**
- Solana fee structure — https://solana.com/docs/core/fees · Helius priority fees — https://www.helius.dev/docs/sending-transactions/priority-fees · https://www.helius.dev/blog/solana-fees-in-theory-and-practice
- pump.fun fees (official page renders tiers as an image) — https://pump.fun/docs/fees · program docs https://github.com/pump-fun/pump-public-docs

### Explicitly unverified items in this report
- pump.fun's exact fee percentages (1.25% bonding curve = 0.95% protocol + 0.30% creator). The official table is an image; figures come from secondary sources. **Re-verify against the on-chain fee program before any EV model uses them.**
- Titan + Beaverbuild = 87.7% of blocks by Sept 2024 — from a search summary of arXiv:2605.04471, not the paper body.
- ShredStream "50–200 ms ahead of gossip" — vendor marketing, no independent measurement found.
- "Average sandwich profit ~$3 by Oct 2025; ~1/3 of sandwich bots at breakeven; 30% at a net loss" — surfaced in search summaries with no traceable primary source. **Do not cite.**
- eToro copy-trading "3.52% below S&P 500" — traces to an unrefereed thesis. **Do not cite.**
- Top-1% profit share / Gini across Solana memecoin trader wallets — **no reliable figure found.**


---

📡 Signals: [free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
