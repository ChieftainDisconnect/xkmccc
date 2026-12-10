---
title: Kronos $0 decision-gate — VERDICT (fails, with evidence)
date: 2026-05-17
harness: scripts/classifier/kronos_gate.py
raw: kronos_gate_raw.csv / kronos_gate_result.json (scratch; reproducible)
status: CLOSED — definitive negative, do not re-litigate
---

# Kronos Gate — Verdict

**Question (operator chose to settle with evidence, not prior):** does Kronos
(shiyu-coder/Kronos, decoder-only K-line foundation model) yield an exploitable
retail trading edge after costs?

**Answer: No. Decisively, on a deliberately fair test.**

## Method (fair by construction; params a-priori, in the harness, pre-result)

- Real Kronos-small + Tokenizer-base, real `predict()` API read from the repo
  (not hallucinated). Liquid **in-distribution BTCUSDT 1h** (its home data, not
  a memecoin straw-man).
- Walk-forward, **look-ahead-free**: each decision consumes strictly past
  candles; the actual next bar only scores it. N = **1500** OOS decisions
  (2026-03-16 → 2026-05-17), locked a-priori (not re-rolled for a flattering N).
- lookback 480, pred_len 1, **sample_count 5** (the low-noise, model-*favourable*
  choice), costs at **both** 5 bps (perp-like) and 10 bps (spot) + 2 bps slip,
  thresholds {0, round-trip-cost}. Every variant reported, no cherry-pick.
- Honest baselines on the same bars: cash, buy&hold, same-cost seeded
  coin-flip, last-return momentum. Decisive bar defined honestly: **positive
  net-of-cost return + Sharpe, OOS, beating the same-cost no-skill trader** —
  NOT "beat buy&hold" (trivial in a down market).

## Result

| | dir-acc | corr(pred,real) |
|---|---|---|
| Raw forecast quality | **0.52** | **0.06** | ← noise-tier |

| Strategy / baseline | net cum | Sharpe |
|---|---|---|
| cash | 0.0% | 0.0 |
| buy&hold (this OOS window) | +5.1% | 0.96 |
| coin-flip @5bps (no-skill, same cost) | −47.8% | −9.8 |
| **Kronos @5bps, thr0** | **−43.1%** | −8.4 |
| **Kronos @5bps, thr=cost** | **−31.5%** | −7.3 |
| **Kronos @10bps, thr0** | **−66.2%** | −15.9 |
| **Kronos @10bps, thr=cost** | **−35.5%** | −10.8 |

Every Kronos variant: deeply negative; loses to cash by 31–66 pts; barely
distinguishable from a same-cost coin-flip; fails the decisive bar on every
count. Its small edge over the always-trading coin-flip comes from trading
*less* (cost-aware threshold), not from predicting better (traded dir-acc 0.526).

## Why this is robust (honesty checks applied, not rigged toward the prior)

- Fair shot given: in-distribution, favourable sampling, generous context,
  lower-bound costs included, cost-aware variant, recent data.
- Failure is structural not marginal: −31% to −66%, not "−2% just missing".
- Strategy-spec independent: dir-acc 0.52 / corr 0.06 are *raw forecast* metrics
  — no trading rule turns that into post-cost profit; 4 variants confirm.
- Pretraining-cutoff caveat: undisclosed by the repo, but the OOS is very recent
  → if anything the test was *generous* (possible leakage would only help it,
  and it still failed). Caveat noted; conclusion unchanged.
- No surprise-positive → no look-ahead audit owed (nothing good to explain).

## Conclusion

Triangulates with: the offline edge backtest (no edge even at zero fees), first
principles (a public MIT-licensed forecaster is the *most* competed-away signal
class — non-exclusive by construction), and **Kronos's own README disclaimer**
("not a production-ready quantitative trading system; stable alpha requires much
more"). Speed/model-sophistication amplifies edge; it does not create one.

**The "what about model X" line is closed with evidence. Do not reopen Kronos
or equivalent public forecasting models without a fundamentally new, falsifiable
mechanism — and even then, gate it at $0 first.**
