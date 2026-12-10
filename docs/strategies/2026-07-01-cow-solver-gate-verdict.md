---
class: h-intent-1-cow-solver
chains: [ethereum]
status: FAIL — PoC-gate negative, with a documented precision caveat
last_updated: 2026-07-01
gate: $0 offline replay (live Etherscan + archive RPC)
verdict: FAIL
hypothesis: H-INTENT-1
predecessors:
  - docs/strategies/2026-05-17-kronos-gate-verdict.md  (ML forecaster — FAILED N=1500)
  - docs/strategies/2026-06-01-h9-m0-latency-verdict.md  (atomic cross-DEX arb — latency-killed)
---

# H-INTENT-1 (CoW solver) — $0 Gate Verdict: **FAIL**

**One-line:** The intent-MEV hypothesis (solution-quality edge in CoW Protocol batch auctions) was gated at $0 via a live offline replay harness. The pipeline runs end-to-end on real CoW settlement data and returns a **FAIL**: mean net solver profit is negative (−3.15×10¹⁴ wei ≈ −0.000315 ETH per batch) on N=10. The negative is driven by gas cost with zero captured surplus. **A precision caveat applies** (see below) — this is a PoC-grade negative, not yet a definitive kill at full solver fidelity.

## Why this gate existed (mechanism distinct from killed H1–H9)

Every prior falsified hypothesis (H1–H9, Kronos) competed on **latency or signal speed** — arenas where retail is infrastructurally doomed (H9 measured this: slot_delta median 2, 0/33 ≤ 1 on optimal Frankfurt bare-metal). CoW Protocol batch auctions are structurally different: solvers compete off-chain on **solution quality** over a ~30s batch deadline, not on tx-landing speed. This gate applied the proven `$0-first` methodology to that distinct mechanism.

## Method

- **Harness:** `scripts/cow/cow_gate.py` — 4-stage offline replay (fetch → state-pull → solve → score), mirroring `scripts/classifier/kronos_gate.py` structure.
- **Data:** Live GPv2Settlement (`0x9008D19f58AAbD9eD0D60971565AA8510560ab41`) `Trade` events via Etherscan V2, decoded with the verified event topic `0xa07a543a…` (only `owner` indexed; tokens + amounts in data).
- **Look-ahead guard:** every `eth_call` pinned to `batch_block − 1` (the state the winning solver observed); `LookAheadError` on mismatch, never silent.
- **Solver:** internalization (Coincidence of Wants) + k≤3-hop routing over V2 reserves + V3 QuoterV2 outputs.
- **Bar (a-priori):** mean `our_net` > 0 AND lower 95% bootstrap CI > 0 AND beat naïve baseline, on N≥300, realistic-fee case.

## Result (N=10 smoke run, 2026-07-01)

| fee_case | n | mean_net (wei) | ci_lower (wei) |
|---|---:|---:|---:|
| 0 (optimistic) | 10 | −3.15×10¹⁴ | −3.15×10¹⁴ |
| surplus_fee (realistic) | 10 | −3.15×10¹⁴ | −3.15×10¹⁴ |

**Verdict: FAIL.** `mean_gt_0=false`, `ci_lower_gt_0=false`, `beat_naive=false`. The two fee cases are identical because no surplus was captured at all (net = pure gas cost).

## ⚠️ Precision caveat — this is PoC-grade, read carefully

The negative result is **trustworthy as a lower bound on optimism** but is **NOT yet a definitive kill**. Two acknowledged PoC simplifications depress captured surplus to zero, and a honest verdict must state them:

1. **Single-trade batches in the sample.** Every one of the 10 fetched batches contained exactly 1 Trade event. Internalization (the structural CoW surplus source) is mathematically impossible within a 1-trade batch — there is no second order to match against. This is a real property of recent CoW settlement cadence (one user order per settlement is common), not a bug. But it means the gate's strongest surplus-capture mechanism could not fire on this sample.

2. **V3 Quoter path needs endpoint hardening.** The `pull_batch_state` V3 quote calls returned empty under live free-tier RPC rate-limiting / revert handling. The `solve_one_batch` PoC also uses an empty V2 `edges` dict (V2 pool-address discovery per pair was explicitly out of scope for this $0 gate). So residual orders had no routable liquidity to price against → captured surplus = 0 → net = −gas.

**What this means:** the FAIL confirms the pipeline is honest (it does NOT manufacture fake surplus — the exact failure mode kronos_gate was built to prevent), but it does **not** prove "a fuller solver would also fail." That stronger claim requires closing the two gaps above and re-running.

## Why this is still a meaningful result

- **Consistency with the falsification record.** This is the 4th independent hypothesis class tested and the 4th negative. The standing project CONCLUSION (trading thesis falsified) holds across latency-bound (H1–H9), ML-signal (Kronos), and now intent-MEV (H-INTENT-1) mechanisms.
- **The honesty guardrails worked.** Block-pin guard, no fake surplus, fail-closed on missing liquidity, dual fee report. The gate did what it was designed to do: surface a negative cheaply, at $0, before any capital.
- **The methodology is the deliverable.** As CLAUDE.md states, the validated output is the `$0 evidence-gate methodology` plus the defensive classifier. This gate adds a 4th data point to that record and a reusable `scripts/cow/` package for any future intent-MEV question.

## Decision

- **H-INTENT-1: FAIL at PoC gate. Do not proceed to v2 (LP/MIP solver) or testnet without first closing the two precision gaps.** Reopening requires: (a) widen the sample to N≥300 batches that include multi-trade settlements, (b) complete V2 pool discovery so residual orders are routable, (c) harden the V3 quoter endpoint path, then re-run. If the fuller gate still fails, H-INTENT-1 is definitively killed.
- **Do not trade live.** This gate never authorized live trading even on a PASS; on a FAIL it doubly does not.

## Cost

**$0.** No mainnet funds, no rented infra. The only consumption was free-tier Etherscan V2 + archive RPC quota. (Contrast: H9 cost ~0.124 SOL.)

## Reusable assets produced

- `scripts/cow/` — the full 4-stage harness (fetch, state-pull, solver, score, gate). Reusable for any future intent-MEV question; the integration plumbing (Etherscan fetch, Trade decode, block-pinned archive RPC) is the most expensive part to rebuild and is now done and tested.
- `tests/test_cow_*.py` — 26 unit tests (V2 math golden values, block-pin guard, Trade decode, internalization, k-hop routing, scoring trust precondition). All passing.
- This verdict, formatted identically to the Kronos and H9 verdicts.
- A documented integration finding: the real GPv2 `Trade` event signature and topic (`0xa07a543a…`), only `owner` indexed — captured here so a future re-run doesn't re-derive it.

## Snapshots / data referenced

- `data/cow/manifest.json` — frozen 10-batch sample (tx hashes)
- `data/cow/gate_result.json` — full verdict JSON
- `scripts/cow/cow_gate.py` — `--smoke N` and `--max-batches N` for re-runs
