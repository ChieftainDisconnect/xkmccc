---
class: h9-atomic-cross-dex-arb
chains: [solana]
status: FAILED — killed at M0 gate
last_updated: 2026-06-01
gate: M0 latency probe (kill-or-confirm)
verdict: FAIL
---
# H9 (Solana atomic cross-DEX arb) — M0 Latency Verdict: **FAIL / KILL**

**One-line:** H9 was the single conditional-surviving edge from the strategy audit — infra-bound, to be killed-or-confirmed by a $0/cheap latency probe before any capital. The probe ran on optimal infrastructure and returned a **decisive FAIL on two independent grounds.** The trading thesis stays falsified; do **not** reopen H9.

## Setup (the most favorable possible)
- **Box:** Latitude.sh `m4-metal-small-fra-1` — bare-metal, Frankfurt, 12c / 61 GB, Ubuntu 24.04. Hourly billing. Destroyed after the run.
- **Network position:** **2.5 ms** TCP connect / **18.5 ms** TTFB to `frankfurt.mainnet.block-engine.jito.wtf` (≈ on top of the Jito Frankfurt block engine). This is about as good as a non-colocated operator gets.
- **RPC:** Helius mainnet. **Submission:** Jito `sendBundle` (Frankfurt) + a direct-`sendTransaction` comparison.
- **Wallet:** a disposable operator wallet, funded 0.30 SOL. ~0.124 SOL spent on the probe; rest recovered.

## The metric
`slot_delta = landed_slot − slot_at_submit` (baselined against **processed** commitment = true chain tip; confirmed-commitment lag was checked and was 0 here, so no inflation). For atomic cross-DEX arb you must land in the **same slot** the spread exists (slot_delta ≤ 1) or a faster searcher already took it.
- **PASS bar:** slot_delta_p99 ≤ 1.
- **FAIL:** slot_delta_p99 ≥ 2 (grave-1 latency loss).

## Results — Jito bundle path (N = 33 landed, tip 0.003 SOL)
| metric | value | PASS bar |
|---|---|---|
| slot_delta min | 2 | — |
| slot_delta **median** | **2** | ≤ 1 |
| slot_delta p90 / **p99** / max | 4 / **5** / 5 | ≤ 1 |
| samples landing **≤ 1 slot** | **0 / 33** | — |
| submit→land latency (median) | 836 ms | — |

slot_delta distribution: `{2: 26, 3: 3, 4: 2, 5: 2}` — **never once ≤ 1.**

### Tip is not a lever
Higher tip landed **worse**, not better (single-shots: 0.003 → slot_delta 2; 0.005 → 3). Tip decides *whether you win the auction*, not *which slot you land in*. slot_delta is latency/timing-bound, not tip-bound.

### Submission path is not a lever
Direct `sendTransaction` (skipPreflight, priority fee 0.5M µlamports/CU), N = 6 attempts: **3 landed (50 % drop rate)**, slot_delta `1, 4, 4`. The lone `1` is noise. Bypassing the Jito auction did **not** help — it was less reliable.

### Submission also rate-limited
The unauthenticated public Jito endpoint returned `-32097 "network congested / rate limited"` under modest submission rates — a second practical blocker for a real loop.

## Why this is a KILL, not a tuning problem — **two independent walls**
1. **Latency wall (this probe):** no accessible submission path (Jito bundle *or* direct) lands in slot 0–1 from a 2.5 ms-away box. Every tuning lever (tip, path, interval, mints) was exhausted. To reach slot_delta ≤ 1 you need infra retail can't cheaply buy (staked SWQoS connections, ShredStream, leader co-location) — a different, expensive, *already-crowded* tier where you must still be the **fastest**, not merely present.
2. **Edge wall (pre-existing, fatal):** the project's own offline backtest shows **−14.5 % mean edge at ZERO fees and ZERO latency** (`scripts/classifier/offline_edge_backtest.py`; memory `project_pumpfun_strategy_no_edge`). Even if wall #1 were beaten for free, the *signal itself* has negative edge. Tuning a negative-edge strategy only changes how fast it loses.

Either wall alone kills H9. Both hold simultaneously.

## Decision
- **H9: FAILED at the M0 gate. Do not build, do not reopen.** Consistent with the standing project CONCLUSION (trading thesis falsified) — this is a fresh, real-funds-adjacent confirmation on optimal infra.
- Reopening requires a **fundamentally new falsifiable mechanism**, gated at **$0** first (paper/offline). A faster box is not a new mechanism.
- **Cost of the kill:** ~0.124 SOL (~$25) + a few hours of a rented box. That is the methodology working — it killed a losing strategy cheaply, before trading capital was committed.

## Reusable assets produced
- `scripts/arb/m0_probe/` — the latency-probe harness (measurement only: 0-value self-transfer + tip; no trading). Reusable for any future Solana submission-latency question. Fixed during this run: Jito `sendBundle` requires `{"encoding":"base64"}`; Jupiter v6 quote endpoint is dead → use `https://lite-api.jup.ag/swap/v1/quote`.
- Raw data: `scripts/arb/m0_probe/m0_results_2026-06-01/` (33 latency samples, spread events, report).

## Snapshots / data referenced
- `m0_results_2026-06-01/latency_samples.jsonl` (N=33), `spread_events.jsonl`, `m0_report.json`.


---

📡 free trading signals — daily picks → [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
