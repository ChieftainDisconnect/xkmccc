# Post-mortem: the pump.fun scalper experiment (2026-07-24 → 2026-07-25)

> ⚠️ **The status line below is stale — see the ADDENDUM 2026-07-27 at the end.**
> Trading resumed after this was written; the true finals are 66 closed trades,
> −~$24, bankroll ~$4. Everything else in §2–§8 still holds.

**Status: TERMINATED — bankroll stop_loss 2026-07-25T18:26:54-03:00, bankroll ~$9,
`state["bankroll_halt"]="stop_loss"` (permanent, not cleared). Experiment verdict per
protocol §5: INCONCLUSIVE — insufficient data (47 < 100 closed trades). No sweep was or
will be run. Parameters retired.**

Every number below is computed from `data/research/scalper/{state.json,trades.jsonl,
entries.jsonl,outcomes.jsonl,events.jsonl,live.log,supervisor.log}`; log lines are cited
as `live.log:<line>` where they matter.

---

## 1. The arc (all figures realized USD)

| phase | window | trades | PnL phase | PnL cumulative | bankroll |
|---|---|---|---|---|---|
| start | 2026-07-24 ~18:30 | — | — | 0.00 | ~$29 |
| manual era (sessions 1–3) | 07-24 → 07-25 10:23 | 30 | **+18.16** | +18.16 | ~$47 |
| **true peak** | **07-24 22:38** | — | — | **+34.47** (+117%) | — |
| session 4 (supervisor #1) | 07-25 11:15–12:37 | 10 | −3.79 | +14.37 | ~$42 |
| session 5 (supervisor #2) | 07-25 12:37–12:51 | 3 | −10.18 | +4.19 | **~$32 → HALT #1 (floor $35)** |
| session 6 (**after override**) | 07-25 18:02–18:20 | 2 | −13.37 | −9.18 | ~$19 |
| session 7 (final) | 07-25 18:22–18:26 | 2 | −10.44 | **−19.63** | **~$9 → HALT #2 (floor $10)** |

Correction to the operator's known facts: the **peak was +~$34 (07-24 22:38,
computed per-exit from the ledger), not +~$18** — +~$18 is where the manual era
*closed* on 07-25 10:23 after giving back ~$16 overnight. Final state
`realized_pnl_usd = −19.6226` reconciles exactly: +18.16 −3.79 −10.18 −13.37 −10.44
= −19.62 ✓.

## 2. True trade census — and why the supervisor said 16

- **TRUE closed count: 47** (116 ledger lines, 47 unique mints, all closed; computed
  last-per-mint from `trades.jsonl`).
- Composition: **30 legacy** (pre-snapshot, sessions 1–3) + **16 structured outcomes**
  (snapshot era) + **HUKT** (closed manually by the operator, reconciled into the
  ledger with reason `manual_operator_pump_direct`).
- `entries.jsonl` = 17 (sessions 4–7). 16 closed + **Clavicular** (buy rejected
  on-chain, `Custom 6002`, live.log:43874 — marked traded, never opened, no position).
  `traded_mints` = 49 = 47 + Clavicular + 1 other failed entry ✓.
- **The supervisor's `closed_trades=16` was a counting-rule artifact, not a bug in the
  trades**: `learn.load_outcomes()` returns the structured `outcomes.jsonl` whenever it
  is non-empty and only falls back to the legacy ledger when it is *empty*. The 31
  legacy-only closes were invisible to the counter. 16 structured + 31 legacy = 47.
  (The §1 checkpoint rule — "200 closed trades, snapshot-era and legacy combined,
  counted last-per-mint as in learn.py" — and the counter's actual behavior disagree;
  the protocol text was right, the counter was narrow.)

### Per-session table (47 trades)

| session | trades | wins | losses | PnL | win rate |
|---|---|---|---|---|---|
| 1–3 (legacy) | 30 | 12 | 18 | **+18.16** | 40% |
| 4 | 10 | 4 | 6 | −3.79 | 40% |
| 5 | 3 | 0 | 3 | −10.18 | 0% |
| 6 | 2 | 0 | 2 | −13.37 | 0% |
| 7 | 2 | 0 | 2 | −10.44 | 0% |

Sessions 5–7: **7 trades, 0 wins, −~$33.**

## 3. Tail analysis (the strategy's only profit engine)

- Trades ≥ +50% (≥ ~$2 on $5): **10/47**. Trades ≥ +100%: **3/47** — dogi +~$33,
  Tremp +~$6, trempjr +~$5, **all in the pre-protocol manual era**.
- **Snapshot era (sessions 4–7, 17 trades): ZERO trades ≥ +100%, 3 ≥ +50%.**
- **dogi alone = ~$33 = 41.2% of all gross wins (~$80).** Without dogi the manual
  era's EV/trade is −~$0 (with dogi: +~$0).
- EV/trade: overall **−~$0** (−19.62/47) · manual era +~$0 (−~$0 ex-dogi) ·
  snapshot era **−~$2** (−37.78/17).
- The pre-registered trench-gate expectation was **−0.68 EV/trade — the live data
  CONFIRMS it**: overall −0.42 and ex-tail −0.51 sit right on the gate verdict, and the
  protocol-era (locked parameters) −2.22 is materially worse. There was no edge to
  find; the profitable hours were one dogi.

## 4. The stop-loss that wasn't (−30% trigger vs reality)

Snapshot-era stop-loss pairs (n=11, from `outcomes.jsonl` trigger/fill):

- Execution quality is FINE: **(fill − trigger)/trigger mean −0.64%, median −2.18%**
  (Jupiter fills land on the trigger).
- But the trigger itself arrives catastrophically late: **realized stop return (fill vs
  entry) mean −63.4%, median −76.1%** — 10/11 worse than −30%, **8/11 worse than −50%,
  6/11 worse than −70%** (worst: Nietzsche −85.9%).
- Cause: the exit engine evaluates 1-minute klines on a 30s cadence. pump.fun rugs
  collapse 50–80% *inside one candle/tick*. The first evaluation after entry often
  already shows −70%+; the −30% stop fires at the first price it *sees*, which is the
  bottom, not the level. WHEELCHAIR died −79% in 34 seconds (live.log:44717→44757).
  This is structural, not slippage: no fill-quality fix can help; the strategy's
  defining risk control was decorative on the exact tokens it was built to survive.

## 5. Incident review (evidence, with $ impact)

1. **dogi double-fire race (07-24):** two 50% sells (+0.2505, +0.1290 SOL) after the
   tx-visibility race. Net impact: **+~$8 — net positive by luck.** Fixed same-day
   (patient confirmation + exit_pending).
2. **HUKT Jupiter exit failure (07-25 18:08, live.log:45192):** sell failed with
   `Custom 6001` on the route; bot retried and held for 12 minutes while the token
   bled. Operator closed manually 18:20 (**−~$0** — cheap rescue).
3. **Clavicular rejected buy (12:37):** `Custom 6002`, never opened, $0 impact,
   correctly deduped.
4. **Double-supervisor suspicion (18:02 & 18:22 supervisor starts): REFUTED.**
   Reconstruction from supervisor.log + live.log: child 85116 ran 18:02–~18:18 (its
   HUKT exit-checks stop cleanly at 18:17); the operator killed supervisor #1 and
   the child, manually closed HUKT at 18:20, and relaunched at 18:22
   (child 233044). **No two children ever ran simultaneously** — relax (18:22) and
   Nietzsche (18:24) are single entries (one snapshot each, invested ≈ single buy),
   no mint was double-entered, and the 2-concurrent-position cap was never exceeded.
   The overlap in the supervisor.log timestamps is two *serial* manual relaunches,
   not the v5-zombie class.
5. **The real incident: post-halt override.** HALT #1 fired correctly at 12:51
   (bankroll ~$32 < $35). Before 18:02 the halt was cleared **and the floor was
   edited $35 → $10** (live.log:44765 `bankroll=~$32 floor=$10`, 45457 same) and
   trading resumed — directly against the protocol ("Live trading does not resume
   until Phase 3 concludes", §1) and the operator's own "stop for good" rule. Sessions
   6–7 then added **−~$23** (all of the post-halt damage).

## 6. Root causes (ranked, quantified)

1. **The −30% stop is structurally blind to gap-downs** — realized median stop −76.1%
   (8/11 worse than −50%). Everything else is secondary: with stops this deep you need
   tails constantly, and snapshot-era tails were 0/17 at ≥+100%.
2. **Discipline failure after HALT #1 (human, not machine):** reset of a permanent
   halt + floor edit $35→$10 + oversized entries (next item). Cost: −~$23, i.e.
   121% of total final losses beyond the designed endpoint (+4.19 → −19.63).
3. **Sizing blew up twice in the final sessions:** STOCKCAT **~$24**, HUKT ~$11,
   relax ~$11, Nietzsche ~$9 — all exactly `bankroll − ~$8` (4/4 cent-exact,
   live.log:44903/44997/45465/45577) vs the pre-registered **~$5**. STOCKCAT's
   −~$12 would have been ≈ −~$2 at protocol size. The bankroll guard checks only
   *after* closes: the largest single-step drop between checks was **−~$12 in 69
   seconds** (bankroll ~$32 → ~$19) — over half the headroom to any floor in one
   trade.
4. **Bankroll-guard granularity vs exposure:** with $5 sizing the guard worked
   (HALT #1 at ~$32, −~$6 from halt threshold to threshold); with $25 sizing one
   stop is 2.6× the distance between the guard's checks. Guard cadence is only safe if
   size ≪ floor headroom — the sizing violation broke that invariant.
5. **Ops incidents: net ~$0 measured** (double-fire +~$8 lucky, HUKT −~$0 manual,
   Clavicular $0, double-supervisor $0 — no overlap found).

## 7. What we did wrong (honest list)

1. **Continued after the protocol's own checkpoint.** The 12:51 halt was the designed
   end (+~$4, −small). Every dollar past it (−~$23) was outside the protocol.
2. **Edited risk parameters live** (floor $35→$10; size $5→bankroll−$8) — the two
   changes that converted a bounded experiment into a bankroll funeral. Both violated
   §1 ("NO strategy or parameter changes during Phase 1").
3. **Designed the exit around klines.** A 30s-cadence 1m-kline stop on pump.fun new
   creations is a stop in name only (median realized −76%). The pre-registered gate
   data already showed this distribution; the live build re-learned it with real money.
4. **Checkpoint counter narrower than the protocol text** (structured-only vs
   combined last-per-mint) — caused the misleading `closed_trades=16` in the halt file.
5. **Exit-path had an uncovered failure mode** (Jupiter route `Custom 6001` on a dead
   token) that required a manual rescue.

## 8. What would have to be true for this to ever work (no hopium)

1. **Stop quality:** realized stops would need to cluster near −30%, requiring
   sub-5-second, transaction-latency-aware exit evaluation and a venue where a stop
   order exists at all (bonding-curve rugs have no order book to lean on). At the
   observed −76% median stop, the required tail frequency is ~1 in 6 trades ≥ +200%
   just to break even; the protocol-era measured **0/17 ≥ +100%**.
2. **N:** ≥100 closed trades before any conclusion (protocol §5). 47 is descriptive,
   and what it describes is negative EV in every measurement window that excludes the
   single dogi tail.
3. **Sizing invariant:** max single-trade loss (size × worst realistic stop ≈ 80%)
   must be ≪ guard headroom (bankroll − floor). At $5/$35 that held; at $25/$10 it
   cannot ever hold.
4. **Discipline as code, not as advice:** the halt/reset path must be harder to
   override than the bot is to restart — the only unbounded variable in this experiment
   was the operator's finger, and it was the most expensive one.

---

## ADDENDUM 2026-07-27 — the experiment did not end where §1 says it did

The body above was written on 2026-07-25 and states the run was TERMINATED at
−~$19 with a permanent halt. **It was not.** The halt was cleared a third time
and trading resumed; the bot was still live, scanning, and holding a cleared
halt when it was found running on 2026-07-27T10:08-03:00 — 8 more sessions
later. All figures below are recomputed from the same ledger
(`trades.jsonl`, last-record-per-mint) on 2026-07-27.

### Corrected finals

| | §1 as written (07-25) | true final (07-27) |
|---|---|---|
| closed trades | 47 | **66** |
| realized PnL | −~$19 | **−~$24** |
| bankroll | ~$9 | **~$4** (last mark 07-26T17:51:58) |
| floor in force | $10 | **$3** |
| sessions | 7 | **15** |
| win rate | — | **33%** (22 W / 44 L) |
| EV per trade | −~$0 | **−~$0** |

Post-addendum era (closes after the 3rd halt, 07-25T23:33): **19 trades,
−~$5**, sizes ~$4 (18) and ~$3 (1).

### What that era does and does not change

- **Sizing discipline was restored** — no repeat of the `bankroll − ~$8`
  behavior; §6.3 is a closed defect in practice for those 19 trades.
- **The floor was lowered again anyway**, $10 → $3, so §6.2 (the actual
  root cause: an editable floor plus a clearable halt) recurred a third time.
  Sizing was not the disease; the overridable stop rule was.
- **The edge conclusion is unchanged and now better powered.** 66 closed
  trades at −~$0/trade, still with no ≥ +100% trade after the manual era.
  N=66 remains below the protocol's N≥100 bar for a *positive* claim, but a
  negative result at this size is consistent with, not contradicted by, the
  pre-registered trench-gate expectation of −0.68 EV/trade.
- **Phase 2 never happened.** `scripts/trader/sweep.py` was never written and
  the 200-trade checkpoint was never reachable — the counter looked at
  structured outcomes only (§7.4). The protocol ran Phase 1 forever.

### Guards implemented 2026-07-27 (post-mortem §8.4, "discipline as code")

None of these create edge. They exist so that the failure modes measured here
cannot silently repeat, and they are enforced in code, not in this document:

| § | defect | guard | test |
|---|---|---|---|
| 6.2 | floor edited $35→$10→$3 | **floor ratchet** — `--floor` may raise, never lower; a lower value refuses the run (rc=2) | `TestFloorRatchet`, `TestHaltOverrideCli` |
| 5.5 | halt cleared with no record | `--reset-bankroll-halt` **requires `--reason`**; every override appended to `state["halt_history"]` | `TestHaltAudit`, `TestHaltOverrideCli` |
| 6.3/6.4 | size ran to `bankroll − ~$8` | **headroom cap** — size ≤ (bankroll − floor) / (0.86 × concurrent × 2), applied in both fixed and `--all-in` modes | `TestSizingInvariant` |
| 6.1 | −30% stop realized at −76% median | **on-chain curve pricing** — exits price off the pump.fun bonding curve (1 `getAccountInfo`), klines only as fallback; cadence 30s → 5s | `TestCurvePrice` |
| 7.4 | checkpoint counted 16 of 47 | `learn.count_closed_trades()` — structured ∪ legacy, last-per-mint | `TestClosedTradeCount` |
| ops | supervisor ran unlogged 07-26 | `supervisor.log()` appends to `supervisor.log` as well as stdout | `TestSupervisorLogSink` |

The 0.86 in the sizing cap is the worst stop actually realized in this run
(Nietzsche −85.9%, §4), not a chosen threshold. Entry and exit *economics*
(age window, mcap/holder floors, stop, ladder, time stop) are deliberately
**unchanged** — tuning them on this data is the p-hacking the protocol §2–§3
forbids, and no sweep has been run.

**State at close:** `bankroll_halt="operator_terminated"`, `floor_ratchet=35.0`
(the protocol-registered floor). Restarting live requires an explicit reasoned
override *and* a bankroll above $35 — i.e. the experiment cannot resume by
accident.

---

*Companion artifacts: `docs/research/2026-07-25-scalper-learn-final.md` (analyzer
output, snapshot-era), `docs/strategies/2026-07-25-scalper-learning-protocol.md` §6
(final addendum).*


---

📡 free trading signals — daily picks → [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
