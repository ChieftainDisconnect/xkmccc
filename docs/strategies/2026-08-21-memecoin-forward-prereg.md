---
title: Pre-registration — H-MC (meme coin birth-time features, forward data)
status: FROZEN
frozen_at: 2026-08-21T02:40-03:00
author: operator + engine
dataset: data/memecoin/forward.jsonl (collection started 2026-08-21T02:20-03:00)
collector: scripts/memecoin/forward_collect.py
knowledge_base: docs/research/memecoin-knowledge/README.md
falsified_prior: H-TRENCH-EARLY, H-SCALPER-LIVE, KOL copy-trade, Kronos, H-PM-2
---

# Pre-registration — H-MC: do any birth-time features predict survival?

> **Frozen before the data was read.** The forward collector started at
> 2026-08-21T02:20-03:00. This document was written at 02:40 the same night, and
> **no row of `forward.jsonl` has been analysed, plotted, or summarised.** That is
> the entire reason this pre-registration is worth anything.

> Changes are made ONLY as dated addenda. A threshold that "just barely" fails is a
> FAIL, not an invitation to move it.

---

## 0. Why this exists

The knowledge base (`docs/research/memecoin-knowledge/README.md`, 20 sections)
measured the meme coin market thoroughly and found **no edge** across every public
cross-section. But §19 demonstrated the specific failure mode of cross-sections:

> A feature that looked like a **25× discriminator** collapsed to a Spearman
> correlation of **−0.151** once the cohort split stopped correlating with the outcome.

Cross-sections cannot answer *"what did a winner look like before it won"* because
they only contain tokens that already resolved. This pre-registration commits, in
advance, to what would count as an answer on **forward** data.

**The strong prior is that every hypothesis below dies.** Five have already died here.
§12's distribution — median peak **1.31×**, 90% giving back half, **81% ending below
entry**, against a **~30%-of-position** round-trip cost — is the standing expectation.

---

## 1. Standing constraints (binding)

- **$0 during the gate.** Read-only public data. No capital, at any stage.
- **No manipulation strategies.** No bundling, sniping, coordinated launches, or
  acting on another party's visible pending intent.
- **Survivorship is banned by construction.** The collector records **every** token it
  first sees, including those that die within minutes. Any analysis that filters the
  universe on an outcome-correlated field is invalid (kill filter K8).
- **Execution realism is mandatory.** §12's cost reality is the floor: a round trip
  costs **~30% of position** at 0.02 SOL sizing, and the median peak is **1.31×**.
  Any EV claim not net of that is void.
- **No look-ahead.** A feature may only use data timestamped at or before the
  decision instant. `age_s` exists so feature age is explicit, never inferred.

---

## 2. The frozen hypotheses

Each is stated as a one-line falsifiable claim with a pre-committed kill number.
**Features are read at first sight (`age_s` at first observation), never later.**

### H-MC-1 — Deployer history predicts survival
**Claim.** Tokens whose creator has a high `creator_created_count` and low
`creator_created_open_ratio` survive materially less often than tokens from
first-time or low-count creators.
**Rationale:** §9 — 660 of 16,249 deployers have *ever* produced one graduating
token; 3,200 wallets made 95% of 310,461 launches.
**Kill:** difference in survival rate between top and bottom creator-count terciles
< **5 percentage points**, or the 95% CI includes zero.

### H-MC-2 — Birth-time bundler control predicts failure
**Claim.** `bundler_mhr` measured at first sight is negatively associated with
survival.
**Rationale:** §6 — bundler_mhr runs 0.096 at birth → **0.95** near graduation → 0.30
after, and market cap *falls* $9,126 → $3,004 across graduation.
**Kill:** Spearman |ρ| between birth `bundler_mhr` and outcome < **0.20**.

### H-MC-3 — Extreme churn is an exclusion filter (one-sided)
**Claim.** Tokens in the **top quartile** of `swaps_per_holder` underperform the
middle quartiles.
**Rationale:** §19 — the relationship is an **inverted U**, not monotone: Q1 14.1%,
Q2 24.4%, Q3 22.6%, **Q4 7.3%** of ATH. Only the extreme is clearly bad.
**Note:** this is deliberately one-sided. §19 already falsified the monotone version
(ρ = −0.151); re-testing it as a ranking signal would be re-litigating a dead result.
**Kill:** Q4 outcome not worse than the Q2–Q3 pooled median by ≥ **30% relative**.

### H-MC-4 — Early holder growth predicts survival
**Claim.** The rate of `holder_count` increase over the first observation window
separates survivors from the rest.
**Rationale:** §18 — holders was the cleanest cross-sectional discriminator (8,670 vs
600), and §6 shows dispersion is the inverse of bundler control. **Untested forward.**
**Kill:** AUC < **0.60** for holder-growth-rate alone predicting the survival label.

---

## 3. Definitions, frozen now

- **Survival label:** a token is `SURVIVED` if, at **≥24h after first sight**, its
  `liquidity` is **≥ $1,000**. (Threshold adopted from the independent deployer index
  in §9 so results are comparable to published work; it means *not dead*, and is
  explicitly **not** a claim about fraud or profit.)
- **Outcome variable for continuous tests:** `max(market_cap) / market_cap_at_first_sight`
  over the observation window — a peak multiple, **not a realised return.** §7 and §12
  both show peak wildly overstates realisable outcome; no EV claim may use it.
- **First sight:** the first row for an address, which carries `age_s` relative to
  `first_seen`. Tokens first seen in `completed` or `near_completion` are **excluded**
  from H-MC-1/2/4 — those are not birth observations.
- **Terciles/quartiles** are computed on the **feature**, never on the outcome.

---

## 4. Sample size, frozen

- **Minimum N = 3,000 tokens first seen in `new_creation`**, each with ≥24h of
  follow-up, before any hypothesis is evaluated.
- Rationale: the kill filter's power table (K7) requires ~618 observations to detect a
  0.10σ effect at 80% power. With **four** hypotheses and Benjamini–Hochberg FDR
  correction at q = 0.05, 3,000 is the honest floor, not a round number.
- If the base survival rate proves so low that survivors number < **50**, the analysis
  is **underpowered and must not be run** — it is reported as INCONCLUSIVE, not as a
  negative. *(Underpowered to prove, fully powered to mislead.)*

---

## 5. Anti-p-hack protocol

- **The four hypotheses above are the complete list.** A fifth requires a new dated
  pre-registration and a fresh, separately-collected window.
- **Evaluation happens exactly once**, when §4's N is reached. No peeking. No interim
  analysis. No "let's just see how it's looking."
- Multiple-comparison correction: **Benjamini–Hochberg FDR at q = 0.05** across all
  four.
- Every reported result must state the N, the CI, and the fact that four hypotheses
  were tested.
- **The dataset is clean today because nothing has been fitted to it.** The moment
  anyone inspects it and then forms a rule, it is burned exactly like the N=383 sample
  in §7, and this document becomes worthless.

---

## 6. Decision semantics

A **PASS** means a birth-time feature showed a pre-registered, multiplicity-corrected
association with survival on forward data. It means **one thing**: the feature is worth
carrying into an offline EV test that includes the full §1 cost floor.

**A PASS IS NOT AUTHORISATION TO DEPLOY CAPITAL.** The standing precedent is
H-SCALPER-LIVE, which was funded *before* its gate returned and lost **−$24.85 over 66
trades**, with every dollar past the designed endpoint coming from overriding the bot's
own stop rule. Capital requires a separate, explicit operator decision recorded here as
an addendum, after an EV test.

A **FAIL** is a useful result and gets a verdict doc with the same weight as the
Kronos, H9 and H-PM-2 verdicts. **Six falsifications have been worth more than six
guesses.**

---

## Addenda (append-only)

*(none — first entry will record the date §4's N was reached and the evaluation run.)*


---

📡 Signals: [free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
