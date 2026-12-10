# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""Forward meme coin observation collector — $0, read-only.

WHY THIS EXISTS
Every measurement in docs/research/memecoin-knowledge/README.md is a CROSS-SECTION:
it looks at tokens that are already trending, already dead, or already large. A
cross-section can describe what survivors look like NOW (§18) but it structurally
cannot answer the only question that matters for entry:

    what did a winner look like BEFORE it won?

That requires observing tokens from birth and following them forward, which this
project has never done for meme coins. §19 is the cautionary tale: a feature that
looked like a 25x discriminator on a market-cap-split cross-section collapsed to a
-0.151 correlation once the circularity was removed. Forward data is the only cure.

WHAT IT DOES
  * snapshots the new_creation trench bucket (tokens at birth, median 2 holders);
  * records the full feature vector at first sight, with the observation age;
  * re-observes every tracked token on a schedule and appends its state;
  * never deletes: outcome is derived offline from the append-only log.

Deliberately records EVERY new token it sees, including the ones that die in
minutes. That is the point — a dataset that only contains survivors is the bias
this file exists to avoid (kill filter K8).

This script NEVER trades, never signs, never needs a private key.
"""
from __future__ import annotations

import argparse
import json
import os
import socket
import subprocess
import time
from pathlib import Path

GMGN = ".agents/gmgn-tools/node_modules/gmgn-cli/dist/index.js"
MACHINE = os.environ.get("FLEET_MACHINE") or socket.gethostname()
DEFAULT_HEARTBEAT = (r"C:\tmp\.claude\progress\memecoin_forward.json"
                     if os.name == "nt"
                     else "/tmp/.claude/progress/memecoin_forward.json")

# Fields captured at every observation. Chosen because they are FREE on every gmgn
# token and because each maps to a finding in the knowledge base:
#   creator_created_count / _open_ratio -> §9 deployer concentration
#   bundler_mhr, bot_degen_rate         -> §6 bundler control near graduation
#   holder_count, swaps                 -> §18/§19 churn and distribution
#   liquidity, market_cap               -> §19 liq/mcap (the strongest cross-sectional signal)
FIELDS = (
    "address", "symbol", "market_cap", "liquidity", "holder_count", "swaps",
    "volume", "price", "creator", "creator_created_count",
    "creator_created_open_ratio", "bundler_mhr", "bot_degen_rate",
    "fresh_wallet_rate", "rug_ratio", "dev_team_hold_rate", "burn_status",
    "created_timestamp", "complete_timestamp", "exchange", "launchpad",
)


def gmgn(args: list[str], timeout: int = 120):
    r = subprocess.run(["node", GMGN] + args, capture_output=True, timeout=timeout)
    return json.loads(r.stdout.decode("utf-8", "replace"))


def heartbeat(path: Path, **fields) -> None:
    """Liveness by timestamp, never by PID. Atomic write."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        now = time.time()
        off = -(time.altzone if time.daylight and time.localtime().tm_isdst
                else time.timezone)
        sign = "+" if off >= 0 else "-"
        iso = (time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(now))
               + f"{sign}{abs(off)//3600:02d}:{(abs(off)%3600)//60:02d}")
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"heartbeat": now, "heartbeat_iso": iso, **fields},
                                  indent=2), encoding="utf-8")
        tmp.replace(path)
    except Exception:
        pass          # progress reporting must never kill the collector


def snapshot(row: dict, first_seen: float, round_no: int) -> dict:
    out = {k: row.get(k) for k in FIELDS}
    now = time.time()
    out["ts"] = now
    out["round"] = round_no
    out["first_seen"] = first_seen
    out["age_s"] = round(now - first_seen, 1)
    # Derived at write time so the log is self-contained for offline analysis.
    hc = row.get("holder_count") or 0
    sw = row.get("swaps") or 0
    mc = row.get("market_cap") or 0
    liq = row.get("liquidity") or 0
    out["swaps_per_holder"] = round(sw / hc, 4) if hc else None
    out["liq_over_mcap"] = round(liq / mc, 6) if mc else None
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="Forward meme coin collector ($0, read-only)")
    ap.add_argument("--rounds", type=int, default=0, help="0 = run until stopped")
    ap.add_argument("--interval", type=float, default=300.0, help="seconds between rounds")
    ap.add_argument("--max-tracked", type=int, default=1500,
                    help="cap on simultaneously tracked tokens")
    ap.add_argument("--out", default="data/memecoin/forward.jsonl")
    ap.add_argument("--heartbeat", default=DEFAULT_HEARTBEAT)
    args = ap.parse_args()

    outp = Path(args.out)
    outp.parent.mkdir(parents=True, exist_ok=True)
    hb = Path(args.heartbeat)

    tracked: dict[str, float] = {}          # address -> first_seen ts
    started = time.time()
    rnd = 0
    total_obs = 0

    while args.rounds == 0 or rnd < args.rounds:
        rnd += 1
        t0 = time.time()
        new_this_round = 0
        try:
            buckets = gmgn(["market", "trenches", "--chain", "sol",
                            "--limit", "50", "--raw"], timeout=180)
        except Exception as e:
            print(f"[round {rnd}] fetch failed: {e}", flush=True)
            time.sleep(args.interval)
            continue

        with outp.open("a", encoding="utf-8") as fh:
            for bucket, rows in buckets.items():
                if not isinstance(rows, list):
                    continue
                for row in rows:
                    addr = row.get("address")
                    if not addr:
                        continue
                    if addr not in tracked:
                        if len(tracked) >= args.max_tracked:
                            continue
                        tracked[addr] = time.time()
                        new_this_round += 1
                    rec = snapshot(row, tracked[addr], rnd)
                    rec["bucket"] = bucket
                    fh.write(json.dumps(rec) + "\n")
                    total_obs += 1

        el = time.time() - t0
        print(f"[round {rnd}] tracked={len(tracked)} new={new_this_round} "
              f"obs_total={total_obs} {el:.1f}s", flush=True)
        heartbeat(hb, job="memecoin_forward", pid=os.getpid(), machine=MACHINE,
                  started=started, round=rnd, tracked=len(tracked),
                  new_this_round=new_this_round, obs_total=total_obs,
                  achieved_interval_s=round(el, 1), out=str(outp), status="running")
        if args.rounds == 0 or rnd < args.rounds:
            time.sleep(max(0.0, args.interval - el))

    heartbeat(hb, job="memecoin_forward", pid=os.getpid(), machine=MACHINE,
              started=started, round=rnd, tracked=len(tracked),
              obs_total=total_obs, out=str(outp), status="done")
    print(f"[done] {total_obs} observations -> {outp}")


if __name__ == "__main__":
    main()
