---
title: Meme coin knowledge base — social/venue intelligence
status: LIVE (append-only, ongoing)
started: 2026-08-21T01:20-03:00
method: browser navigation of Reddit + X, operator-directed
---

# Meme coin knowledge base

Running notes from social/venue reconnaissance. **Intelligence gathering, not a
trading plan.** Nothing here is capital-authorized; the project's $0-gate rules
(`docs/strategies/2026-08-12-hypothesis-kill-filter.md`) still bind everything.

---

## 1. THE BIG FIND — DeFade's public post-mortem (independent corroboration)

Source: `r/solana`, u/O_Parent, 2026-08-16, "Update on DeFade (the memecoin
analyzer…)". A builder running a **live, dated, forced outcome ledger** on
memecoin entry signals. This is the closest thing to an independent replication
of our own findings that we have seen, and it was published voluntarily including
the losses.

### 1.1 His first cohort lost almost everything

> **17 fires, median return −96% at 24h.**

Independent confirmation of our own no-edge result, from a different builder, a
different pipeline, a different feature set.

### 1.2 The losses were NOT rugs — they were tops

This is the single most valuable line in the post:

> *"Only 1 of the signalled tokens ever entered my own rug database, and several
> are still alive today. I had built a rug detector and pointed it at a problem
> that wasn't rugs."*

**Directly mirrors our own conclusion** that the rug classifier is loss-avoidance
only and not an entry signal. Two independent teams reached the same verdict.

### 1.3 Momentum scoring is a top-buying machine

> Every bad fire happened mid-vertical — the 1h change at the moment of firing
> ranged from **+137% to +578%**. The three fires that actually ran afterwards had
> 1h changes between **+3% and +28%**.

His fix: invert momentum past the extremes; beyond +120%/hour it is capped and
labelled "PARABOLIC — LATE".

**Implication for us:** any feature that rewards "already went up a lot" is
buying tops. Our own trench-gate features should be audited for this.

### 1.4 Thin-book markup signature — a concrete, testable feature we never had

> A **>50% hourly move with under 15% liquidity growth** is someone marking up an
> empty order book. Signature of his worst fires: price up several hundred percent
> on a **stable $19–33k pool**.

This is a clean, computable filter. We never tested it.

### 1.5 High turnover is NOT wash trading (he nearly shipped the wrong rule)

> He almost rejected anything trading over **5× market cap per day** — it would have
> rejected 30% of candidates **and every signal that ever worked**. One genuine
> runner did **18.5× turnover and ran 3.3×**.
>
> Real wash signature = **high volume plus a price that went nowhere over six
> hours.** Over one hour even a real runner looks flat between legs.

**Timeframe matters:** the same metric is noise at 1h and signal at 6h.

### 1.6 A silent integration bug voided an entire cohort

> Two components disagreed about a response shape — one returned reputation nested,
> the reader expected it flat — so **serial ruggers scored as CLEAN with no error
> logged anywhere.** Every fire in that cohort was made without a signal it claimed
> to be using.

Same bug class as the two found in our own collector (substring fee matching, book
sort order). **Silent-default failures are the dominant risk in this work.**

### 1.7 His post-fix numbers — and why they are NOT yet evidence

Replaying corrected rules blocked 12 of 17 historical fires including every bad
one, while preserving the three that ran. Post-fix live: **9 signals, 9 tokens**,
peak multiples **56.8× / 37.9× / 16.2× / 15.9× / 6.6× / 4.6× / 3.5× / 1.5× / 1.0×**
— 78% reached 2×, 56% reached 5×.

**Read the caveats, they are his own and they are correct:**
- *"Nine calls is not evidence… a sample small enough that two bad weeks would erase it."*
- **Peak multiple is not realised return** — *"it's what was theoretically on the table."*
- A third of the set drew down **30%+** even while working.

Our K7 power table says detecting a modest edge needs **hundreds** of trades. N=9
is nowhere near it. Treat as an interesting hypothesis generator, **not** a result.

### 1.8 The business result is the notable part

**350+ paying users, 1,000+ free, 22 on API keys** — for a memecoin *scanner*.
*(Correction 2026-08-21: these counts are the builder's own Reddit claim and could not be
independently verified — DeFade's site publishes no user numbers. Its PRICING is verified
at $19/$29/$79 per month from defade.org/pricing. Treat the user counts as self-reported.)*
Our own rug-classifier-as-a-product failed its $0 test (~27% recall, no decay
signal). His did not fail commercially. The difference appears to be **breadth**
(29 modules, 4 chains, browser/extension/mobile/Telegram/API distribution) rather
than a better core detector.

Site: `defade.org`.

---

## 2. Venue quality map — where signal is NOT

| Venue | Verdict |
|---|---|
| **r/CryptoMoonShots** | **DEAD. Pure shill.** Top post of the entire week had **5 upvotes**; every entry is self-promotion with 1–3 comments. Zero signal. |
| **r/wallstreetbets** | **Equities only.** Top-25 of the week contains **no meme coin content** at all. Not a crypto venue. |
| **r/CryptoCurrency** | Macro sentiment and news, not coin-level alpha. |
| **r/solana** | **The best of the four.** Actual builders posting method and data. The DeFade post and a "310,461 launches indexed across 16,249 deployer wallets" post both came from here. |

**Lesson: the "moonshot" subs are where promoters go, not where information is.**
The builder subs carry the real content.

---

## 3. Macro sentiment snapshot (2026-08-21)

From r/CryptoCurrency top-of-week:
- *"Market turns to greed for first time since January"*
- **$3.1B of crypto shorts liquidated in 24h**
- Fed minutes: officials saw need for **rate hike if inflation doesn't cool**
- Trump-linked World Liberty Trust granted bank status; Barron Trump reported at $150M from crypto
- Recurring "mid-term election pump" narrative

Regime read: risk-on returning, with a hawkish-Fed counterweight. Sentiment is
context, not signal.

---

## 4. X / Twitter — operator's own feeds

Main feed is **AI/cybersecurity**, not crypto. Crypto content is confined to curated lists rather than the main feed.

### $GOAT — a case study in the revival narrative
From a curated crypto list (Aug 2026):
- Peaked around **$17.5M** market cap ~11 months prior; chart shows the textbook
  shape — one vertical spike, then permanent flatline.
- Trading around **$61.27K** market cap when shilled — roughly **99.6% below ATH**.
- community posts allege the project was abandoned by its developer, and a named large account that had
  publicly backed the narrative early later distanced itself.
- Accounts still posting *"This can 100M Guys!!!!"* and *"$Goatcoin to 100M GO!!!!"*
  against that chart.
- One bull argument was a wallet holding 12% that *"has only been buying and never
  sold in 11 months — and just got active again."*

**Pattern to file:** "OG coin revival / CTO (community takeover)" is a recurring
narrative applied to **already-dead** tokens. The 99.6%-down chart is visible to
everyone posting about it. Dormant-whale-reactivation is used as the bull thesis.

---

## 5. Open questions worth testing at $0

1. **Thin-book markup filter** (§1.4): >50% 1h move with <15% liquidity growth.
   Cleanly computable from data we already collect. Never tested by us.
2. **Momentum inversion** (§1.3): does capping/penalising >+120%/1h improve any
   historical cohort we hold? Our trench-gate features may have the top-buying bias.
3. **6h wash signature** (§1.5): high volume + flat 6h price. Timeframe-sensitive.
4. **Deployer-reputation integrity check**: does *our* pipeline have a silent
   default like §1.6? Worth an explicit assertion test.

None of these are capital-authorized. All are $0-gateable.

---

## Sources
- r/solana — u/O_Parent, DeFade update, 2026-08-16 (13 pts, 11 comments)
- r/solana — "310,461 launches indexed across 16,249 deployer wallets", u/paulf280
- r/CryptoMoonShots, r/CryptoCurrency, r/wallstreetbets — top of week, 2026-08-21
- X — a curated crypto list, posts dated Aug 3 2026


---

## 6. LIVE pump.fun lifecycle data (2026-08-21, gmgn-cli, N=179 tokens)

Pulled directly from the three trench buckets. This is the clearest stage-by-stage
picture of the machine we have assembled.

| Metric (median) | new_creation | near_completion | completed |
|---|---|---|---|
| tokens sampled | 60 | 59 | 60 |
| market cap | **$2,504** | **$9,126** | **$3,004** |
| holder count | **2** | 59 | 184 |
| **bundler_mhr** | 0.096 | **0.95** | 0.30 |
| bot_degen_rate | 0.004 | **0.238** | 0.012 |
| fresh_wallet_rate | 0.000 | 0.062 | 0.020 |
| rug_ratio | 0.000 | 0.000 | 0.078 |
| from >500-launch factories | 8/60 | 5/59 | 12/60 |

### 6.1 The two findings that matter

**(a) Tokens approaching graduation are ~95% bundler-held (median).**
`bundler_mhr` runs 0.096 at birth → **0.95 just before completion** → 0.30 after.
The median near-completion token is almost entirely controlled by coordinated
wallets. Graduation is not a crowd forming; it is a float being held. `bot_degen_rate`
tells the same story: 0.004 → **0.238** → 0.012.

**(b) Completed tokens are worth LESS than near-completion ones.**
Median market cap **falls** from $9,126 (near_completion) to $3,004 (completed).
Graduation is the distribution event, not the beginning of one. Anyone buying the
"it graduated" milestone is buying the exit.

This is quantitative support for what the MEMEDb forensics concluded qualitatively
and for why the completed-stage entry backtested at **−14.5% even at zero fees**.

### 6.2 Industrial supply — the launch factories

Serial deployers observed live in a single window:

| deployer (truncated) | launches | fraction still open |
|---|---:|---:|
| 8NJ7Ujpji8uMF2675mqa… | **20,120** | **0.73%** |
| 8ZN71XTdVo8yRovnGLmN… | 13,427 | 1.35% |
| 7FVfSdnR9VPGjMtmBP1H… | 13,021 | 0.96% |
| FCUPh2jMpii3kPmLmSEi… | 5,823 | 0.64% |
| F5XvCe4233m6mHRbkkq2… | 4,287 | 4.01% |
| B1cJJMstShf6oGhJ1bmB… | 3,709 | 2.40% |

Median creator across the sample has launched **3** tokens; the tail launches
**twenty thousand**. Under **1.5% of a factory's launches stay open.** The supply
side is industrial spam, and `creator_created_count` + `creator_created_open_ratio`
are already available on every token as a free filter.

### 6.3 What this does NOT say

It does not identify a winner, and it is a single window. It describes the
*structure* of the market, not an entry. Consistent with §1: the informative work
is characterising the machine, not predicting which token runs.


---

## 7. MEASURED: what actually happens after a GMGN signal fires (N=383)

The signal feed exposes `first_trigger_mc` (market cap when the token first
signalled) and both `ath` and current `market_cap`. That makes it a free,
already-recorded outcome ledger. Pulled all 18 signal types, deduped by token.

**N = 383 signalled Solana tokens, 2026-08-21.**

| From first signal | median | p25 | p75 | max |
|---|---|---|---|---|
| **PEAK** multiple (`ath / first_trigger_mc`) | **1.67×** | 1.20× | 3.18× | **251.3×** |
| **CURRENT** multiple (`market_cap / first_trigger_mc`) | **0.70×** | 0.19× | 1.00× | 52.6× |

| Threshold | Peak | Current |
|---|---|---|
| ≥2× | **39%** | 7% |
| ≥5× | 13% | — |
| ≥10× | 6% | — |
| ≥1× (not underwater) | — | **26%** |

### 7.1 The finding

**Things do explode. 39% of signalled tokens reach 2× at some point, 6% reach 10×,
and one reached 251×.** So the premise "projects that genuinely explode" is real
and measurable — explosions happen constantly.

**And the median holder is still down 30%.** Current median is **0.70×**, and
**74% of signalled tokens are underwater** against their own first-signal price.

The gap between those two rows is the entire problem:

| token | peak | now |
|---|---:|---:|
| GS | **251.3×** | **0.08×** |
| NASCAT | 109.6× | 0.86× |
| YIELDR | 66.4× | 0.78× |
| TikTok | 83.4× | 1.91× |

GS went up **251×** and is now **92% below** the price at which it signalled.

### 7.2 Why this matters more than any other number here

This is **DeFade's "peak multiple is not what you realise" caveat (§1.7), measured
on N=383 instead of N=9.** Entry signals are not the binding constraint —
**39% of them touch 2×**. The binding constraint is the **exit**.

And the exit is precisely where this project has already failed with real money:
the scalper's −30% stop realised at a **median −76%** because it priced exits off
1-minute klines on a 30-second poll (`docs/research/2026-07-25-scalper-postmortem.md`).

**A 251× peak is worth exactly nothing to a system that cannot exit.** Every
falsified hypothesis here has been an entry hypothesis. This dataset says the
entry side is not even the hard part.

### 7.3 What would have to be tested (all $0)

Not "which token will run" — that is answered, badly, by 39% of them. Instead:
1. Given an entry at `first_trigger_mc`, what exit rule realises a positive median?
   Peak-to-current decay is severe, so the answer is likely "a fast one".
2. What is the *time* distribution from first signal to ATH? If it is minutes, the
   exit must be automated and the scalper's poll-interval failure is fatal again.
3. Does any pre-signal feature separate the 6% that reach 10× from the 74% that end
   underwater — measured on forward data, not this burned sample.

**This sample is now BURNED for hypothesis generation** (it has been inspected).
Any test of a rule derived from it must run on a fresh forward window — the same
discipline that produced the H-TRENCH-EARLY pre-registration.


---

## 8. MEASURED: the explosion lasts ~2 minutes (n=43)

Pulled 1-minute klines for a sample of signalled tokens, from the first signal
timestamp forward 6 hours, and timed the peak.

**Minutes from first signal to PEAK:**

| stat | value |
|---|---|
| **median** | **2.0 min** |
| p25 | 0.0 min |
| p75 | 9.5 min |
| max | 87 min |
| peaked within **5 min** | **60%** |
| peaked within 15 min | 79% |
| peaked within 60 min | 98% |

**And the giveback:**
- peak multiple median **1.80×**
- 6h-end multiple median **0.48×** (down 52%)
- **81% gave back more than half their peak within 6 hours**

### 8.1 This closes the loop on the whole project

Combine with §7: **39% of signalled tokens touch 2×**, the peak arrives at a
**median of 2 minutes**, and **81% surrender half of it within hours**.

So the "explosion" is real, common, and **roughly a two-minute event.**

Now put that against how this project actually lost money. The live scalper
exited off **1-minute klines on a 30-second poll**. That is about **four
observations inside the entire median opportunity**, and its −30% stop realised at
a **median −76%** (`docs/research/2026-07-25-scalper-postmortem.md`).

**The exit machinery was structurally incapable of operating on the timescale the
opportunity actually exists on.** That is not a signal failure and it is not bad
luck; it is a resolution mismatch, and it was measurable in advance.

### 8.2 What this does and does not license

**Does:** it identifies, for the first time in this project, a *specific and
mechanically fixable* failure rather than a generic "no edge". Every prior verdict
said the entry had no predictive content. This says the entry has plenty (39% touch
2×) and the exit ran at the wrong clock speed.

**Does NOT:** license capital, or claim an edge exists net of costs. Hard caveats:
- **n=43** with usable klines, from a **burned** sample (already inspected).
- Peak is measured from the first kline close in the window — **not** from an
  entry a real order could have obtained.
- **No fees, no slippage, no fill modelling.** At 2-minute holds on thin pump.fun
  pools, those are not rounding errors; the scalper's round-trip cost drag was
  **30% of position** at 0.02 SOL size.
- A 2-minute window demands automated sub-minute exits. That is not the sub-slot
  race H9 died to, but it is decidedly not manual either.

### 8.3 The honest next test ($0, forward-only)

The question is no longer "which token runs". It is:

> Given entry at the first signal, does ANY exit rule realise a positive median
> net of real costs — and can it run fast enough to matter?

That is answerable offline on **forward** data with the machinery already built:
`scripts/pm_gate/replay.py` proves order-book replay works, and NautilusTrader's
`LatencyModel` exists precisely to charge decision-to-landing delay honestly
(`docs/infra-notes/2026-08-20-nautilus-trader-usage-analysis.md`).

**Pre-register it before running it.** This sample is burned; the previous five
falsifications all held because the kill number was written first.


---

## 9. Independent deployer index — 310,461 launches, 16,249 wallets

Source: `r/solana`, u/paulf280, 2026-08-19. Someone independently indexing pump.fun
deployers by resolving each token back to the wallet that created it and walking
that wallet's full history. **Method is stated and it is sound** — worth more than
the headline numbers.

### 9.1 Concentration

| | |
|---|---|
| wallets indexed | 16,249 |
| launches indexed | 310,461 |
| **3,200 wallets** | **295,431 launches — 95% of everything** |
| **700 wallets with 100+ launches each** | **242,069 tokens between them** |
| busiest single wallet | **2,352 launches** |

### 9.2 Survival — the number that matters

For the 2,035 wallets where he could verify 10+ launches:

- **mean dead rate 99.6%**
- **1,904 of 2,035 wallets (93.6%) have NEVER had a single launch survive** — not one
  that still holds liquidity.
- **Only 660 wallets in the entire 16,249-wallet index have EVER produced a token
  that cleared pump.fun's ~$69k graduation threshold.**

### 9.3 Why the method is credible

He states his definitions before his conclusions, which is the opposite of most
posts in this space:
- *"Dead"* = pair under **$1k liquidity**. He explicitly says this **does not mean
  fraud** — *"tokens die for boring reasons too."*
- Deployer resolved from the **Create transaction, not the mutable creator field,
  because that field can be transferred and often is.** (This is exactly the kind of
  detail that silently corrupts a naive index.)
- Only wallets with **10+ verifiable launches** are counted; anything less is excluded.
- *"There are legitimate reasons to launch a lot of tokens. I'm measuring what
  happened, not intent."*
- Discloses he runs a tool on the data, and declined to link it.

### 9.4 What it confirms and what it adds

**Confirms** our §6 live sample independently: we observed factories at 20,120 /
13,427 / 13,021 launches with under 1.5% still open; his index says the mean dead
rate across sampled deployers is **99.6%** and 93.6% of them have never had a single
survivor.

**Adds** the denominator we never had: **660 wallets out of 16,249 have ever produced
a single graduating token.** That is **4%** of deployers, ever, on a threshold of only
~$69k.

**Interpretation for us:** the supply side is not a market of many independent
creators — it is a small number of industrial factories plus a long tail that has
never produced anything that lived. Any feature keyed on *creator history*
(`creator_created_count`, `creator_created_open_ratio` — both free fields on every
gmgn token) is separating two genuinely different populations, not splitting noise.

---

## 10. Incidental — Solana protocol changes worth knowing

From the Solana Changelog (Aug 13, 2026) via r/solana:
- **Slot times reducing 300ms → 250ms** (testnet); 350ms → 300ms (testnet/devnet).
- Blockspace raised **60M → 100M CU** per block; transaction size **1232 → 4096 bytes**.
- Aug 12 2026: a Terraswitch routing incident hit **Frankfurt**, where several Solana
  validators are hosted. No downtime — insufficient stake affected to breach the
  ~33.33% consensus threshold.

Filed for context only. Note the Frankfurt detail is the same location H9's latency
gate was run from; that hypothesis remains dead on its own measurement.


---

## 11. What the crowd itself says (r/memecoins, 145-comment thread)

Thread: *"Where do people find the meme coins early?"* — the highest-comment thread in
r/memecoins by a wide margin (145 vs. single digits elsewhere). **The structure of the
thread is the finding.**

### 11.1 Roughly 90% of it is not information

The overwhelming majority of the 145 comments are people asking to be let into a
Discord (*"can i join?"*, *"lmk what's your disc"*, *"Add me on dc bro"*, *"Teach me
bro"*), bot-removed spam, or AutoModerator karma rejections. **The thread is a
recruitment funnel, not a knowledge exchange.** Nobody answers the question publicly.

### 11.2 The few substantive answers all say the same thing

> *"You need to be in a cabal to get a scare or an early signal… Solana is a very
> closed community."*

> *"It's mostly just knowing people, networking for the most part."*

**The crowd's own answer to "where is the early signal" is: private networks.** Not a
screener, not a filter, not a public feed. That is consistent with everything measured
in §6–§9 — the public surface carries the tape *after* the coordinated wallets are
already positioned.

### 11.3 One trader independently describes our §6 measurement

> *"Early is risk. The number of rug pulling bundlers early is insane. Oh it's up to
> 25k about to graduate you're $200 in? Not anymore fam instantly down to 2.3k. Stick
> w over 100k as beginner"*

That is a retail trader describing, from the losing side, **exactly the structure we
measured**: bundler control peaking near graduation (`bundler_mhr` median **0.95**)
and market cap collapsing after it (median **$9,126 → $3,004**). Independent
qualitative confirmation of a quantitative result.

### 11.4 One usable heuristic, and the honest failure report

- *"always check the bundle % before buying. If it's more than 2 digits, run."*
  (i.e. bundle share ≥10% ⇒ avoid.) Cheap, computable, consistent with §6.
- The one commenter who described a real method — *"quality discords, trackers,
  tracking top traders, notification alerts"* — closed with **"If I could be home
  24/7, I definitely could of became extremely good at it"** and *"it's been a year
  since I've done meme coins."* That is a description of not succeeding, and of the
  attention cost being the binding constraint. It matches §8: a **2-minute** median
  window is not compatible with human attention.

### 11.5 Cross-reference

u/paulf280 — author of the 310,461-launch deployer index (§9) — appears in this thread
promoting `api.cabal-hunter.com`. His r/solana disclosure ("I do run a tool built on
this data. Not linking it") was therefore **honest**; he disclosed the conflict where
it mattered and withheld the link there. That raises, not lowers, confidence in §9.

### 11.6 Net

Three independent sources now agree the public surface has no early signal:
our own measurements (§6–§8), the DeFade ledger (§1), and the crowd's own testimony
(§11.2). The disagreement is only about what to do instead — and "join a cabal" is
not a $0-gateable mechanism, nor one this project would pursue (prereg §3: no
manipulation strategies, no acting on coordinated launches).


---

## 12. §8 SUPERSEDED — full sample n=204. The pilot was optimistic.

§8 reported n=43. The measurement was rerun across the full signalled set.
**n=204 usable.** Every headline number moved against the hypothesis.

| | §8 pilot (n=43) | **FULL (n=204)** |
|---|---|---|
| median minutes to peak | 2.0 | **4.0** |
| p75 minutes to peak | 9.5 | **19.0** |
| peaked ≤2 min | — | 46% |
| peaked ≤5 min | 60% | **55%** |
| peaked ≤15 min | 79% | **71%** |
| peaked ≤60 min | 98% | **91%** |
| **peak multiple (median)** | **1.80×** | **1.31×** |
| 6h-end multiple (median) | 0.48× | **0.53×** |
| **gave back >50% of peak** | 81% | **90%** |
| **ended BELOW entry** | — | **81%** |

### 12.1 The correction, stated plainly

The small sample was **rosier than the truth**. Median peak fell from **1.80× to
1.31×**, and giveback rose from **81% to 90%**. Reporting the pilot as a headline was
premature — the same small-sample optimism this project has documented repeatedly
(H-TRENCH-EARLY's validate edge of +0.0335 that became −0.6594 on holdout).

**n=43 was not enough. It is recorded here rather than quietly overwritten.**

### 12.2 What survives, and it is the important part

The *direction* is unchanged and now rests on 4.7× the sample:

- **The window is minutes.** Median 4.0, with 71% peaking inside 15 minutes.
- **The giveback is near-total.** 90% surrender more than half their peak.
- **81% end below where they started.**

And the median peak of **1.31×** is the number that matters most: on a venue where
the round-trip cost drag was measured at **30% of position** at 0.02 SOL sizing, a
1.31× median peak is **inside the cost floor**. Not close to it — inside it.

### 12.3 Consequence for §8.3's proposed test

§8.3 asked whether any exit rule realises a positive median net of costs. **The full
sample largely answers it in advance: no.** You would need to capture near the *peak*
of a 1.31× median move, within a ~4-minute window, on an asset that 81% of the time
ends below entry, while paying ~30% round-trip.

That is not an exit-tuning problem. **The distribution does not contain the money.**

This is consistent with — and arrives at the same place as — the offline backtest
that returned **−14.5% at zero fees**, DeFade's **−96% median at 24h**, and the live
scalper's **−$24.85 over 66 trades**. Four independent measurements, one answer.

### 12.4 Status

**No pre-registration will be written for the §8.3 exit test.** The measurement that
would have justified it now argues against it. Writing a gate for a hypothesis whose
own descriptive statistics already fail is how projects burn months.

The knowledge here is real and worth keeping — the lifecycle structure (§6), the
deployer concentration (§9), the crowd's own testimony (§11) and this distribution
are all durable, reusable facts. **None of them is an edge.**


---

## 13. Launchpad landscape — pump.fun is NOT the biggest

Token creation counts by launchpad (gmgn `cooking stats`, 2026-08-21):

| launchpad | tokens created | chain |
|---|---:|---|
| **fourmeme** | **466,380** | BSC |
| **pump** | **173,777** | Solana |
| flap | 62,437 | — |
| pons_v2 | 19,361 | — |
| noxa | 11,524 | — |
| trench | 10,399 | — |
| bonk | 2,553 | Solana |
| bags | 2,194 | — |
| pools | 1,580 | — |
| clanker | 436 | Base |
| sugar / heaven | 0 | — |

**~750,000 tokens across tracked launchpads.** four.meme on BSC has issued **2.7× more
tokens than pump.fun** — a fact worth knowing, since essentially all of this project's
prior work (and most public research) is pump.fun/Solana-centric. The BSC side is
larger by volume of issuance and almost entirely unexamined here.

Not a recommendation to go there. Noted because the sampling frame we have used has
been narrower than the market.

---

## 14. THE CLOSER: "trending" means "recovering from a crash" (n=100)

Pulled the top 100 trending Solana tokens by 24h and compared current market cap to
each token's **own** all-time-high market cap (`history_highest_market_cap`).

| Trending tokens vs their own ATH | |
|---|---|
| **median** | **15.6% of ATH — an 84.4% drawdown** |
| still ≥90% of ATH | **3%** |
| still ≥50% of ATH | 17% |
| still ≥25% of ATH | 38% |
| median trending market cap | $53,962 |

Sample from the live list:

| symbol | mcap | ATH mcap | from ATH | 24h change |
|---|---:|---:|---:|---:|
| COCKROACH | $15,407 | $437,081 | **−96.5%** | +402.6% |
| **GOAT** | $11,876 | $880,876 | **−98.7%** | +328.7% |
| TZU | $4,898 | $233,275 | −97.9% | +48.1% |
| GrokBot | $15,153 | $327,918 | −95.4% | +284.3% |
| Council | $24,659 | $324,896 | −92.4% | +901.3% |
| KIRK | $455,607 | $3,056,745 | −85.1% | +4,901.4% |

### 14.1 What this means

**The "trending" list is not a list of things going up. It is a list of corpses
twitching.** The median entry is **84% below its own peak**, and only **3%** are
anywhere near their highs. The enormous 24h percentage changes (+900%, +4,901%) are
bounces off near-zero bases — a token down 98% that doubles is still down 96%.

This is the mechanism behind §7's peak-vs-current gap, visible in a single snapshot:
things that already exploded are what appears on discovery surfaces, **after** the
explosion.

### 14.2 It closes the loop on the operator's own feed

**$GOAT appears on this live trending list at −98.7% from ATH** — the same token being
promoted in a curated crypto list (§4) with *"This can 100M Guys!!!!"*. The
X list, the trending screener, and the ATH data are all describing the same object:
a token **98.7% below its peak** that moved +328% off the floor and therefore surfaced
as "trending."

**Every public discovery surface examined in this document — moonshot subreddits,
memecoin subreddits, X promotion lists, and the trending screener — is structurally
biased toward showing tokens AFTER their move.** That is not a flaw in any one of
them; it is what "discovery" mechanically means when ranking is driven by recent
change.

---

## 15. Bottom line of this knowledge base

**What is true (measured, multiple independent sources):**
1. Explosions are real and frequent — 39% of signalled tokens touch 2× at some point (§7).
2. They last **minutes** — median 4.0 to peak, 71% inside 15 min (§12).
3. They are **not capturable at our cost structure** — median peak 1.31×, 90% give back
   half, 81% end below entry, against a ~30%-of-position round trip (§12).
4. Supply is industrial — 3,200 wallets made 95% of 310,461 launches; **660 of 16,249
   deployers have EVER produced one graduating token** (§9).
5. Graduation is the distribution event — bundlers hold **95%** just before it, and
   median market cap **falls** $9,126 → $3,004 after (§6).
6. Public discovery surfaces show tokens **after** the move — trending median is
   **15.6% of ATH** (§14).
7. The crowd's own answer to "where's the early signal" is **"be in a cabal"** (§11).

**What this knowledge is good for:** understanding the machine, avoiding losses, and
recognising every one of these patterns on sight. **It is not an edge, and four
independent measurements now say so** (offline backtest −14.5% at zero fees; DeFade
−96% median; live scalper −$24.85; this document's n=204 distribution).

No capital is authorized by anything in this file.


---

## 16. BSC / four.meme — the gap closed. It is the same machine, worse.

§13 flagged that four.meme (BSC) has issued **466,380 tokens vs pump.fun's 173,777**
— 2.7× more — and that every prior analysis here was Solana-only. Gap now closed with
the same measurement applied to BSC.

**Top 100 trending BSC tokens vs their own all-time-high market cap:**

| | **BSC** | Solana (§14) |
|---|---|---|
| median % of ATH | **10.9%** | 15.6% |
| **median drawdown** | **−89.1%** | −84.4% |
| still ≥90% of ATH | **0%** | 3% |
| still ≥50% of ATH | **5%** | 17% |
| still ≥25% of ATH | 19% | 38% |
| median trending mcap | **$22,968** | $53,962 |

**BSC is strictly worse on every measure.** Not one of the top 100 trending BSC tokens
is within 90% of its own high. The median is **89% down**, and the median trending
market cap is **less than half** Solana's.

Live sample:

| symbol | mcap | ATH | from ATH | 24h |
|---|---:|---:|---:|---:|
| 现金猫 | $68,204 | $1,312,767 | **−94.8%** | +1,716% |
| 牛来 | $142,856 | $2,463,676 | **−94.2%** | +3,664% |
| Meme | $16,844 | $375,453 | **−95.5%** | +324% |
| sauce | $659,150 | $2,530,813 | −74.0% | +18,473% |

Same signature as §14, more extreme: enormous 24h prints (+18,473%) that are bounces
off near-zero on tokens already down 74–95%.

### 16.1 Two things worth noting

**(a) More issuance, less value.** BSC has **2.7× the token count** and roughly **half**
the median trending market cap, with deeper drawdowns. Higher supply, thinner demand.
Volume of launches is not a proxy for opportunity.

**(b) It is a different linguistic market.** A large share of the BSC trending list is
Chinese-language (牛来, 现金猫, 哈夫币, 金融便利). Any social-signal approach built on
English-language Reddit/X — which is everything in §1–§11 — has **no visibility into
this half of the market at all**. That is a genuine, structural blind spot in the
method, not just in the data.

### 16.2 Verdict on the gap

Closing it did not find an opportunity; it found the same machine running hotter. The
value is that the sampling frame is no longer silently Solana-only, and the blind spot
in (b) is now documented rather than unknown.

**This completes the venue sweep.** Solana, BSC, Base (clanker, 436 tokens), and the
English-language social surface have all been measured or characterised. The seven
findings in §15 hold across all of them.


---

## 17. The blind spot, quantified: BSC is a Chinese-language market, Solana is not

§16.1(b) flagged that English-language social sources have no visibility into the
Chinese-language half of BSC. That was an assertion. Here it is measured.

Method: split the top-100 trending list on each chain by whether the token's
symbol/name contains CJK characters (Chinese/Japanese/Korean ranges). Crude proxy for
community, but unambiguous and reproducible.

| | **BSC** | **Solana** |
|---|---|---|
| **CJK-named share of trending** | **55%** | **2%** |
| CJK median market cap | $33,380 | $13,560 |
| CJK median % of ATH | **15.9%** | 13.7% |
| Latin median market cap | $20,612 | $53,821 |
| Latin median % of ATH | **7.1%** | 16.5% |

### 17.1 Two chains, two separate markets

**BSC trending is 55% CJK-named. Solana trending is 2%.** These are not one market
with a language skew; they are **two largely disjoint communities** running the same
mechanism on different chains.

### 17.2 The counterintuitive part

On BSC, the **CJK-named tokens are the healthier cohort** — median 15.9% of ATH and
$33,380 market cap, versus **7.1%** and $20,612 for the Latin-named ones. The
Latin-named BSC tokens are the **deadest cohort measured anywhere in this entire
document**, worse than Solana's trending median (15.6%) and worse than BSC overall
(10.9%).

Read plainly: **BSC's meme market is primarily a Chinese-language market, and the
English-named tokens on it are the afterthought** — smaller, deader, and drawn down
harder.

### 17.3 What this does to the method

The blind spot is now sized. Every social source used in §1–§11 — r/CryptoMoonShots,
r/memecoins, r/solana, r/CryptoCurrency, r/wallstreetbets, X — is English-language.
That means:

- We have **zero social visibility into 55% of BSC's trending market**, and
- that 55% is the **better-performing half of that chain**.

This does not imply an opportunity is hiding there. §16 already showed BSC as a whole
is worse than Solana on every drawdown measure, and the CJK cohort's 15.9% of ATH is
still an **84% median drawdown** — the same machine, not an exception to it.

What it does mean is that any future claim of the form *"we have surveyed the meme
coin social surface"* would be **false as stated**. The survey covers the
English-language surface of a market that is, on its largest launchpad by issuance,
majority non-English.

### 17.4 Caveat

CJK characters in a ticker are a proxy for the community behind a token, not proof of
it. A Chinese-named token can have an English-speaking community and vice versa. The
55% / 2% split is large enough that the direction is not in doubt; the exact figures
should be treated as indicative.

---

**Sweep status: complete.** Venues measured — Solana, BSC, Base, and the
English-language social surface. One documented, sized blind spot (§17). Seventeen
sections. The seven findings in §15 hold across every venue examined, and nothing
found in any of them is an edge.


---

## 18. What SURVIVORS look like — the first cohort here that isn't dead

Everything above measured the dead. This measures what is still alive: the top-100
Solana trending list split into **survivors** (>$1M market cap, n=42) and
**micro-caps** (<$100k, n=18).

| median | **SURVIVORS (>$1M)** | **MICRO (<$100k)** | ratio |
|---|---:|---:|---:|
| market cap | **$4,742,340** | $57,118 | 83× |
| liquidity | $307,308 | $18,761 | 16× |
| **liquidity / market cap** | **0.065** | **0.328** | **0.2×** |
| swaps 24h | 7,346 | **12,634** | 0.58× |
| **holders** | **8,670** | 600 | 14× |
| % of own ATH | 32.9% | 30.7% | ≈ same |

### 18.1 Three findings, two of them counterintuitive

**(a) Micro-caps trade MORE than survivors, with 14× fewer holders.**
12,634 swaps across 600 holders is **~21 swaps per holder**. Survivors: 7,346 swaps
across 8,670 holders is **~0.85 swaps per holder**. That is a **~25× difference in
churn intensity**.

This is DeFade's "wash signature" (§1.5) appearing as a *structural property of the
micro-cap cohort* rather than a per-token flag: **massive trading among almost nobody.**
`swaps / holder_count` is a free, computable discriminator on every token, and it
separates these cohorts by 25×. We have never used it.

**(b) Liquidity/mcap is INVERTED from the intuitive direction.**
Micro-caps carry **0.328** liquidity-to-market-cap; survivors only **0.065**. A
micro-cap is mostly pool — its "market cap" is barely more than the liquidity sitting
in it. A survivor is valued at **15× its pool**, meaning real holders price it above
what is tradeable. High liq/mcap is not a health signal; it is a smallness signal.

**(c) Survivors are NOT less drawn down.** 32.9% of ATH versus 30.7% — essentially
identical. **Being large does not mean being near your high.** Even the survivor
cohort sits ~67% below its own peak. In the top-10 by market cap: Buttcoin at **0.0%
of ATH** with an $11.7M cap, TROLL at 17.1%, CATE at 36.8%.

### 18.2 The one thing that actually separates them

**Holders: 8,670 vs 600.** That is the cleanest single discriminator in the table —
larger than the liquidity gap and in the opposite direction to swaps. Survivors are
distinguished by **distribution**, not by activity. The micro-cap cohort has the
*trading* but not the *holders*; the survivor cohort has the *holders* and comparatively
little trading.

Which is the same conclusion §6 reached from the other end: **bundler concentration
(95% near graduation) is the disease, and holder dispersion is what a survivor has.**

### 18.3 Honest limits

- This is a **cross-section of currently-trending tokens**, not a longitudinal study.
  It shows what survivors look like *now*, not what they looked like *before* they
  survived — which is the question that would actually matter for entry.
- Survivorship bias is total by construction: these are the ones that lived.
- It suggests `swaps / holder_count` and holder growth as features worth testing
  **on forward data**, not as a rule to act on. The distribution facts of §12 are
  unchanged by this section.

**This does not reopen anything.** It characterises the far end of the same
distribution whose median is −84%.


---

## 19. §18's features TESTED — and the headline one mostly fails

§18 proposed `swaps / holder_count` as a "25× discriminator". That comparison split
cohorts **by market cap** and then observed a difference — which is close to circular.
Tested properly here: n=**349** unique tokens across Solana and BSC, pulled under four
different sort orders to avoid ranking bias, correlated against `% of own ATH`.

### 19.1 Spearman rank correlation vs % of ATH

| feature | ρ | verdict |
|---|---:|---|
| **liquidity / market cap** | **−0.527** | strong |
| **market cap** | **+0.470** | strong |
| holders | +0.159 | **weak** |
| **swaps / holder** | **−0.151** | **weak — §18 not supported** |

**§18's headline is corrected.** `swaps/holder` correlates at only **−0.151**. The 25×
gap in §18 was substantially an artifact of defining the cohorts by market cap and then
measuring something that co-varies with market cap. This is the same circularity trap
the kill filter warns about (K8: the universe must not be selected on the outcome).

### 19.2 The two "strong" features are mostly size restated

`liq/mcap` at −0.527 and `mcap` at +0.470 point the same way for the same reason: small
tokens are mostly liquidity pool (§18.1b), and big tokens sit closer to their highs. So
both largely reduce to **"large tokens are less drawn down"** — near-tautological and
not actionable as an entry signal. A correlation is not an edge when it is a definition.

### 19.3 The genuinely non-obvious result: the relationship is NON-MONOTONIC

Quartiling by churn (this split is on the *feature*, not the outcome, so it is not
circular):

| quartile | median swaps/holder | median % of ATH | median holders |
|---|---:|---:|---:|
| Q1 lowest churn | 0.12 | 14.1% | 13,030 |
| **Q2** | 1.22 | **24.4%** | 3,911 |
| **Q3** | 13.00 | **22.6%** | 712 |
| **Q4 highest churn** | **37.18** | **7.3%** | 283 |

**It is an inverted U.** Q2 and Q3 (24.4%, 22.6%) beat Q1 (14.1%). Only **Q4 is clearly
bad at 7.3%** — roughly a third of the middle quartiles.

That non-monotonicity is exactly why the linear correlation looked weak: **a monotone
rank statistic cannot see an inverted U.** The usable content is not "less churn is
better"; it is narrower and one-sided:

> **Extreme churn (≳37 swaps per holder) marks the worst cohort** — median 7.3% of ATH
> on 283 holders. Very low churn is *also* not the best bucket.

### 19.4 What this episode is worth

The feature was proposed in §18 and **falsified in §19 within the same session, at $0.**
That is the process working: a plausible 25× discriminator became a −0.151 correlation
once the circularity was removed.

What survives is a **one-sided exclusion filter** (avoid the top churn quartile), not a
ranking signal — and it is measured on a cross-section of already-trending tokens, so it
would still need forward validation before meaning anything. §12's distribution is
unchanged.

**Nothing here is an edge.** It is one more honest negative, which is what this file has
produced at every step.


---

## 20. Forward collector built — the one thing a cross-section cannot do

Every measurement in §1–§19 is a **cross-section**: tokens already trending, already
dead, or already large. §18 showed what survivors look like *now*; §19 showed how
badly a cross-section misleads when the split correlates with the outcome (a "25×
discriminator" collapsed to ρ = −0.151 once the circularity was removed).

A cross-section structurally **cannot** answer the only question that matters for
entry:

> **What did a winner look like BEFORE it won?**

That needs forward observation from birth, which this project has never collected for
meme coins. Now it does.

### 20.1 `scripts/memecoin/forward_collect.py`

- Snapshots all three trench buckets — **new_creation** (median 2 holders, §6),
  near_completion, completed — every 5 minutes.
- Records a 21-field vector per observation plus `age_s` since first sight, and
  derives `swaps_per_holder` and `liq_over_mcap` at write time so the log is
  self-contained.
- Fields were chosen because each maps to a finding already in this file:
  `creator_created_count` / `_open_ratio` (§9), `bundler_mhr` / `bot_degen_rate` (§6),
  `holder_count` / `swaps` (§18–19), `liquidity` / `market_cap` (§19's strongest
  cross-sectional signal).
- **Append-only. Nothing is ever deleted, and every new token is recorded including
  the ones that die in minutes.** A dataset containing only survivors is precisely the
  bias this file exists to avoid (kill filter K8).
- Heartbeat progress file; liveness judged by timestamp, never by PID.
- Read-only. No keys, no signing, no orders. $0.

Smoke-tested: 2 rounds, 195 unique tokens tracked, 360 observations, all three buckets
populated, derived fields computing correctly. **Now running open-ended at 5-minute
cadence.**

### 20.2 What it will and will not license

**Will enable**, once enough time has passed: a genuine longitudinal answer to whether
any birth-time feature separates the tokens that later run from the ~99% that do not —
measured forward, on data not inspected when the hypothesis was formed.

**Will not license capital.** §12 stands: median peak 1.31×, 90% give back half, 81%
end below entry, against a ~30%-of-position round trip. Forward data could change what
we *know*; it does not change what that distribution currently says.

**And it must be pre-registered before it is analysed.** The data being collected now
is clean precisely because no hypothesis has been fitted to it yet. The moment someone
looks first and forms a rule second, it becomes as burned as the N=383 sample in §7.
That discipline is the only reason the five prior falsifications in this project held.

---

**Knowledge base status: 20 sections.** The measurement work on public cross-sections
is complete and saturated. The only genuinely new information now available is
*forward* information, and it is being collected as of 2026-08-21.


---

## 21. Pre-registration written BEFORE the forward data was read

`docs/strategies/2026-08-21-memecoin-forward-prereg.md` — frozen 2026-08-21T02:40-03:00,
**20 minutes after collection started and before a single row was analysed.**

That timing is the whole point. §7's N=383 sample is burned because it was inspected
before any hypothesis was formed. This dataset is clean, and stays clean only if the
rules are fixed first.

**Four hypotheses, each with a pre-committed kill number:**

| | claim | kill if |
|---|---|---|
| **H-MC-1** | deployer history predicts survival (§9) | tercile gap < 5 pp, or CI includes 0 |
| **H-MC-2** | birth-time `bundler_mhr` predicts failure (§6) | \|ρ\| < 0.20 |
| **H-MC-3** | extreme churn is a one-sided exclusion filter (§19) | Q4 not worse than Q2–Q3 by ≥30% relative |
| **H-MC-4** | early holder growth predicts survival (§18) | AUC < 0.60 |

**H-MC-3 is deliberately one-sided.** §19 already falsified the monotone version
(ρ = −0.151); re-testing it as a ranking signal would be re-litigating a dead result.
Only the inverted-U's bad tail is carried forward.

**Frozen in advance:** survival = liquidity ≥ $1,000 at ≥24h (adopted from §9's
independent index so results are comparable); minimum **N = 3,000** birth observations
with 24h follow-up; Benjamini–Hochberg FDR at q = 0.05 across all four; evaluation
happens **exactly once**, with no interim peeking.

And an explicit underpowered clause: if survivors number **< 50**, the analysis is
reported **INCONCLUSIVE and not run** — underpowered to prove is still fully powered to
mislead.

**A PASS licenses one thing: an offline EV test including the full cost floor.** Not
capital. The standing precedent is H-SCALPER-LIVE, funded before its gate returned,
which lost −$24.85 over 66 trades.

---

**Knowledge base status: 21 sections. The public cross-sectional work is complete and
saturated; the forward experiment is running under a frozen pre-registration.** Nothing
further can be learned about meme coins from data that already exists — only from time
passing.
