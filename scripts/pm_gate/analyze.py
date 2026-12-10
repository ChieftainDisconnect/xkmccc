"""Derive the R4/persistence and edge-distribution results from collected rows.

Reads the JSONL written by collect.py and reports, per stratum:
  * coverage (rounds, wall-clock span, market-hours) -- the quantity prereg §8
    thresholds on, which is NOT the row count;
  * the distance-to-bound distribution (edge; >0 would be a violation);
  * the fee-free (F=0) stratum separately, where the bound reduces to the pure
    question "does the book ever cross at all", with no cost term to hide behind;
  * near-miss persistence: how long states within one tick of crossing survive,
    which is the only empirical handle on R4 when violations are absent.

Reports numbers. Does not render verdicts -- §6/§9 do that.
"""
from __future__ import annotations
import json, statistics as st, sys, collections
from pathlib import Path

TICK = 0.001

def load(p):
    rows = []
    with open(p, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows

def q(vals, pct):
    if not vals: return float("nan")
    s = sorted(vals); k = (len(s)-1)*pct
    lo, hi = int(k//1), min(int(k//1)+1, len(s)-1)
    return s[lo] + (s[hi]-s[lo])*(k-lo)

def main(path):
    rows = load(path)
    if not rows:
        print("NO DATA -- refusing to report a clean run on an empty file"); return
    ts = [r["ts"] for r in rows]
    span_h = (max(ts)-min(ts))/3600.0
    rounds = len(set(round(t,0) for t in ts))
    markets = len({r["basket_id"] for r in rows})
    print(f"rows                 {len(rows):,}")
    print(f"distinct markets     {markets}")
    print(f"wall-clock span      {span_h:.2f} h")
    print(f"MARKET-HOURS         {markets*span_h:.1f}   (prereg §8 needs >=2,000 for H-PM-2)")
    print(f"                     -> {100*markets*span_h/2000:.1f}% of the required sample")
    print(f"gas price gwei       median {st.median([r['gas_price_wei'] for r in rows if r.get('gas_price_wei')])/1e9:.1f}")
    print()

    viol = [r for r in rows if r["edge"] > 0 and r["fully_filled"]]
    print(f"VIOLATIONS (edge>0, fully filled):  {len(viol)}")
    if viol:
        for v in viol[:20]:
            print(f"   {v['iso']} {v['basket_id'][:12]} {v['side']} S=${v['notional']:.0f} "
                  f"edge={v['edge']:+.5f} cat={v['category']}")
    print()

    print(f"{'stratum':28s} {'side':9s} {'S':>5s} {'n':>7s} {'fill%':>6s} "
          f"{'med edge':>10s} {'p99':>10s} {'MAX edge':>10s} {'med fee':>9s}")
    by = collections.defaultdict(list)
    for r in rows:
        by[(r["category"], r["side"], r["notional"])].append(r)
    for k in sorted(by):
        g = by[k]
        e = [x["edge"] for x in g]
        fill = 100.0*sum(1 for x in g if x["fully_filled"])/len(g)
        print(f"{k[0]:28s} {k[1]:9s} {k[2]:5.0f} {len(g):7,d} {fill:6.1f} "
              f"{st.median(e):+10.5f} {q(e,0.99):+10.5f} {max(e):+10.5f} "
              f"{st.median([x['fee_total'] for x in g]):9.5f}")
    print()

    # Fee-free stratum: F=0, so the bound is the pure "does the book cross" test.
    f0 = [r for r in rows if r["fee_rate"] == 0.0]
    print(f"FEE-FREE STRATUM (rate==0, bound reduces to sum(price) vs 1.0): n={len(f0):,}")
    if f0:
        for side in ("buy_all","sell_all"):
            s = [r for r in f0 if r["side"]==side and r["fully_filled"]]
            if not s: continue
            e = [r["edge"] for r in s]
            print(f"   {side:9s} n={len(s):6,d}  med={st.median(e):+.5f}  "
                  f"MAX={max(e):+.5f}  crossings={sum(1 for x in e if x>0)}")
    print()

    # Near-miss persistence: the only empirical handle on R4 absent violations.
    NEAR = -TICK
    print(f"NEAR-MISS PERSISTENCE (edge > {NEAR:+.4f}, i.e. within one tick of crossing)")
    runs, cur = [], {}
    for r in sorted(rows, key=lambda x: x["ts"]):
        key = (r["basket_id"], r["side"], r["notional"])
        near = r["edge"] > NEAR and r["fully_filled"]
        if near:
            cur.setdefault(key, [r["ts"], r["ts"]])
            cur[key][1] = r["ts"]
        elif key in cur:
            a,b = cur.pop(key); runs.append(b-a)
    for k,(a,b) in cur.items(): runs.append(b-a)
    n_near = sum(1 for r in rows if r["edge"] > NEAR and r["fully_filled"])
    print(f"   near-miss observations: {n_near:,} ({100*n_near/len(rows):.2f}% of rows)")
    if runs:
        print(f"   episodes: {len(runs)}  median {st.median(runs):.1f}s  "
              f"p90 {q(runs,0.9):.1f}s  max {max(runs):.1f}s")
    else:
        print("   no near-miss episodes")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv)>1 else "data/pm_gate/window.jsonl")
