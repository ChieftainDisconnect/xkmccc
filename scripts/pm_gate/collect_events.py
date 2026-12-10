# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""H-PM-1 multi-outcome coherence collector -- $0, read-only.

H-PM-2 (binary complements) is DEAD -- docs/strategies/2026-08-20-h-pm-2-gate-verdict.md.
This puts the untested member of the family under measurement: mutually-exclusive,
exhaustive multi-outcome events.

Basket construction: Polymarket presents an N-candidate race as N separate binary
markets grouped under one negRisk event. Buying one YES share of every outcome costs
SUM(ask_i) and pays exactly $1, because exactly one outcome resolves true. So the
bound is  SUM(ask_i) < 1 - F,  with  F = rate * SUM p_i(1-p_i)  (prereg Addendum 3).

The sell-side bound is deliberately NOT asserted here: minting a complete set across
N outcomes goes through Polymarket's NegRiskAdapter rather than a plain CTF split, so
the mirror inequality is not the same operation. Not asserted beats asserted wrongly.

Reuses the sweep / fee / heartbeat logic already verified in collect.py.
"""
from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

from collect import (FEE_RATE_UNKNOWN, FEE_RATES, MACHINE, NOTIONALS, _MATCH_ORDER,
                     books_batch, fee_per_share, gas_price_wei, get, heartbeat,
                     local_offset, sweep)

GAMMA = "https://gamma-api.polymarket.com"
BOOK_CHUNK = 40          # cap legs per /books request; large events are chunked


def fetch_events(limit: int, min_legs: int) -> list[dict]:
    """Live negRisk events carrying at least `min_legs` tradeable outcomes."""
    out: list[dict] = []
    offset = 0
    while len(out) < limit and offset < 1200:
        try:
            page = get(f"{GAMMA}/events?closed=false&limit=100&offset={offset}", timeout=40)
        except Exception as exc:
            print(f"[events] fetch failed at offset {offset}: {exc}")
            break
        if not page:
            break
        for ev in page:
            if not ev.get("negRisk"):
                continue
            legs = []
            for m in ev.get("markets") or []:
                if m.get("closed") or not m.get("clobTokenIds"):
                    continue
                try:
                    tids = json.loads(m["clobTokenIds"])
                except Exception:
                    continue
                outs = m.get("outcomes")
                if isinstance(outs, str):
                    try:
                        outs = json.loads(outs)
                    except Exception:
                        outs = None
                yes_idx = outs.index("Yes") if (outs and "Yes" in outs) else 0
                if len(tids) > yes_idx:
                    legs.append({
                        "token": tids[yes_idx],
                        "label": m.get("groupItemTitle") or str(m.get("question", ""))[:40],
                    })
            if len(legs) >= min_legs:
                out.append({
                    "event_id": str(ev.get("id")),
                    "title": str(ev.get("title") or "")[:80],
                    "neg_risk_id": ev.get("negRiskMarketID"),
                    "legs": legs,
                })
        offset += 100
    return out[:limit]


def category_rate(ev: dict) -> tuple[str, float]:
    """Documented fee rate by event title. Unknown -> most expensive (conservative)."""
    blob = str(ev.get("title") or "").lower()
    for cat in _MATCH_ORDER:            # longest-first: geopolitics before politics
        if cat in blob:
            return cat, FEE_RATES[cat]
    return "unknown", FEE_RATE_UNKNOWN


def books_for(tokens: list[str]) -> list[dict] | None:
    """Chunked batch fetch. A single missing leg voids the whole basket."""
    acc: list[dict] = []
    for i in range(0, len(tokens), BOOK_CHUNK):
        part = books_batch(tokens[i:i + BOOK_CHUNK])
        if part is None:
            return None
        acc.extend(part)
    return acc


def observe_event(ev: dict, rate: float, cat: str, gas: int | None) -> list[dict]:
    tokens = [leg["token"] for leg in ev["legs"]]
    t0 = time.time()
    books = books_for(tokens)
    if books is None:
        return []
    span = time.time() - t0
    ts = time.time()
    iso = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(ts)) + local_offset()

    rows: list[dict] = []
    for notional in NOTIONALS:
        prices: list[float] = []
        filled_all = True
        thin = 0
        for b in books:
            vwap, filled, _ = sweep(b.get("asks") or [], notional)
            if vwap <= 0:
                thin += 1
                filled_all = False
                prices.append(0.0)
                continue
            if filled < notional - 1e-6:
                filled_all = False
            prices.append(vwap)
        if thin:
            # A leg with no asks cannot be bought at all, so the basket is not
            # purchasable. Recording it as a cheap basket would be a fiction.
            continue
        sum_price = sum(prices)
        fee_total = sum(fee_per_share(rate, p) for p in prices)
        rows.append({
            "ts": ts, "iso": iso, "event_id": ev["event_id"], "title": ev["title"],
            "kind": "negrisk_event", "n_legs": len(prices), "side": "buy_all",
            "notional": notional, "sum_price": round(sum_price, 6),
            "fee_total": round(fee_total, 6),
            "edge": round(1.0 - sum_price - fee_total, 6),
            "fully_filled": filled_all, "fetch_span_s": round(span, 3),
            "gas_price_wei": gas, "fee_rate": rate, "category": cat,
            "min_leg": round(min(prices), 6), "max_leg": round(max(prices), 6),
        })
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(description="H-PM-1 multi-outcome collector ($0)")
    ap.add_argument("--events", type=int, default=40)
    ap.add_argument("--min-legs", type=int, default=3)
    ap.add_argument("--rounds", type=int, default=1)
    ap.add_argument("--interval", type=float, default=120.0)
    ap.add_argument("--out", default="data/pm_gate/events.jsonl")
    ap.add_argument("--heartbeat",
                    default=(r"C:\tmp\.claude\progress\pm_gate_events.json"
                             if os.name == "nt"
                             else "/tmp/.claude/progress/pm_gate_events.json"))
    args = ap.parse_args()

    outp = Path(args.out)
    outp.parent.mkdir(parents=True, exist_ok=True)
    hb = Path(args.heartbeat)

    print(f"[events] fetching negRisk events (min_legs={args.min_legs}) ...", flush=True)
    evs = fetch_events(args.events, args.min_legs)
    if not evs:
        print("[events] EMPTY -- aborting rather than reporting a clean run on no data")
        return
    tot_legs = sum(len(e["legs"]) for e in evs)
    print(f"[events] {len(evs)} events, {tot_legs} legs, "
          f"largest={max(len(e['legs']) for e in evs)}", flush=True)
    for e in evs[:6]:
        print(f"    {len(e['legs']):3d} legs  {e['title'][:60]}", flush=True)

    started = time.time()
    tot_obs = tot_viol = 0
    for rnd in range(1, args.rounds + 1):
        r0 = time.time()
        gas = gas_price_wei()
        n_obs = n_viol = 0
        with outp.open("a", encoding="utf-8") as fh:
            for ev in evs:
                cat, rate = category_rate(ev)
                for row in observe_event(ev, rate, cat, gas):
                    fh.write(json.dumps(row) + "\n")
                    n_obs += 1
                    if row["edge"] > 0 and row["fully_filled"]:
                        n_viol += 1
                        print(f"  [VIOLATION] {row['title'][:40]} legs={row['n_legs']} "
                              f"S=${row['notional']:.0f} edge={row['edge']:+.5f}", flush=True)
        el = time.time() - r0
        tot_obs += n_obs
        tot_viol += n_viol
        print(f"[round {rnd}] {n_obs} obs, {n_viol} viol, {el:.1f}s", flush=True)
        heartbeat(hb, job="pm_gate_events", pid=os.getpid(), machine=MACHINE,
                  started=started, round=rnd, rounds_target=args.rounds,
                  events=len(evs), legs=tot_legs, obs_total=tot_obs,
                  violations_total=tot_viol, achieved_interval_s=round(el, 2),
                  out=str(outp), status="running")
        if rnd < args.rounds:
            time.sleep(max(0.0, args.interval - el))

    heartbeat(hb, job="pm_gate_events", pid=os.getpid(), machine=MACHINE,
              started=started, round=args.rounds, rounds_target=args.rounds,
              events=len(evs), legs=tot_legs, obs_total=tot_obs,
              violations_total=tot_viol, out=str(outp), status="done")
    print(f"[done] {tot_obs} observations -> {outp}")


if __name__ == "__main__":
    main()
