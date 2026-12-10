# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""H-PM coherence-violation collector — $0, read-only, no account.

Implements the observation half of
`docs/strategies/2026-08-12-prediction-market-gate-prereg.md`.

What it does, per snapshot:
  * pulls the full L2 order book for every token in the tracked universe;
  * walks the book to a target notional S (never top-of-book — §5.1);
  * computes the coherence bound  Σ ask < 1 − F  and its mirror  Σ bid > 1 + F,
    where F is the MEASURED Polymarket taker fee  rate × Σ p(1−p)  (Addendum 3);
  * writes one JSONL line per (basket, S) observation so persistence (R4) can be
    derived offline from first/last-seen timestamps.

Stated biases — all make a violation LOOK MORE REAL, so a negative result is strong:
  - quoted book size is taken at face value (real fills can be worse);
  - no latency between observation and hypothetical execution is charged;
  - unknown market category defaults to the HIGHEST fee rate (conservative:
    it can only suppress violations, never invent them).

This script NEVER trades, never signs, never needs an API key.
"""
from __future__ import annotations

import argparse
import json
import os
import socket
import time
import urllib.request
import urllib.error
from dataclasses import dataclass, asdict
from pathlib import Path

CLOB = "https://clob.polymarket.com"
GAMMA = "https://gamma-api.polymarket.com"
POLYGON_RPCS = (
    "https://polygon-bor-rpc.publicnode.com",
    "https://polygon.drpc.org",
    "https://1rpc.io/matic",
)

# Taker fee rates, read from https://docs.polymarket.com/trading/fees on 2026-08-12.
# Makers pay 0%. fee = shares * rate * p * (1-p).
#
# Verified against Polymarket's own worked fee table (Crypto, 100 shares):
#   p=0.50 -> 100 * 0.07 * 0.50 * 0.50 = $1.75  (docs: $1.75)
#   p=0.10 -> 100 * 0.07 * 0.10 * 0.90 = $0.63  (docs: $0.63)
#
# ORDER MATTERS: this is matched as a substring against market text, and
# "geopolitics" CONTAINS "politics". Longest-first ordering is enforced at
# import time below so a fee-free geopolitics market is never charged 0.04 —
# that bug would silently destroy the zero-fee stratum, which is the only
# regime still cost-comparable to the zero-fee period studied in arXiv:2508.03474.
FEE_RATES = {
    "geopolitics": 0.0, "world events": 0.0,
    "economics": 0.05, "politics": 0.04, "mentions": 0.04, "culture": 0.05,
    "weather": 0.05, "finance": 0.04, "sports": 0.05, "crypto": 0.07,
    "tech": 0.04, "other": 0.05,
}
_MATCH_ORDER = sorted(FEE_RATES, key=len, reverse=True)   # longest substring wins

# Unknown category -> most expensive rate. Conservative by construction:
# over-charging can only suppress violations, never invent them.
FEE_RATE_UNKNOWN = 0.07

NOTIONALS = (10.0, 50.0, 200.0)   # frozen in prereg §5.1; $50 is the decision size

MACHINE = os.environ.get("FLEET_MACHINE") or socket.gethostname()
DEFAULT_HEARTBEAT = (r"C:\tmp\.claude\progress\pm_gate_collect.json"
                     if os.name == "nt"
                     else "/tmp/.claude/progress/pm_gate_collect.json")


def get(url: str, timeout: int = 20):
    req = urllib.request.Request(url, headers={"User-Agent": "pm-gate/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def gas_price_wei() -> int | None:
    """Sampled per snapshot — prereg §4 requires measuring gas, not assuming it.

    NOTE: all three endpoints return HTTP 403 to urllib's default User-Agent.
    A UA header is mandatory, not cosmetic. Endpoints are tried in order so one
    node being down does not silently blank the gas column.
    """
    body = json.dumps({"jsonrpc": "2.0", "method": "eth_gasPrice",
                       "params": [], "id": 1}).encode()
    for url in POLYGON_RPCS:
        req = urllib.request.Request(url, data=body,
                                     headers={"Content-Type": "application/json",
                                              "User-Agent": "pm-gate/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return int(json.loads(r.read().decode())["result"], 16)
        except Exception:
            continue
    return None


def sweep(levels: list[dict], notional: float) -> tuple[float, float, int]:
    """Walk an L2 side to `notional` USDC of shares.

    CRITICAL: the CLOB returns BOTH sides sorted best-LAST (asks descending,
    bids ascending). Verified against live data 2026-08-12. Iterating forwards
    would sweep the WORST prices first and silently invent violations.

    Returns (size_weighted_avg_price, notional_filled, levels_consumed).
    A short fill (filled < notional) is returned as-is, never extrapolated —
    the caller decides whether that depth tier counts.
    """
    spent = shares = 0.0
    used = 0
    for lv in reversed(levels):                       # best first
        px = float(lv["price"])
        avail_sh = float(lv["size"])
        if px <= 0:
            continue
        want_sh = (notional - spent) / px
        take = min(avail_sh, want_sh)
        if take <= 0:
            break
        spent += take * px
        shares += take
        used += 1
        if spent >= notional - 1e-9:
            break
    if shares <= 0:
        return 0.0, 0.0, 0
    return spent / shares, spent, used


def fee_per_share(rate: float, p: float) -> float:
    """Polymarket taker fee for ONE share at price p:  rate * p * (1-p)."""
    return rate * p * (1.0 - p)


@dataclass
class Observation:
    ts: float                 # unix seconds, local-clock snapshot start
    iso: str                  # ISO-8601 with local offset (operator-facing)
    basket_id: str
    kind: str                 # "binary" | "negrisk_group"
    n_legs: int
    side: str                 # "buy_all" (underpricing) | "sell_all" (overpricing)
    notional: float
    sum_price: float          # Σ size-weighted leg price
    fee_total: float          # F, per 1-unit basket
    edge: float               # >0 means a violation net of fees
    fully_filled: bool        # every leg reached the target notional
    book_ts_skew_s: float     # max spread between leg book timestamps (§5.3)
    fetch_span_s: float       # wall-clock to fetch all legs of this basket
    gas_price_wei: int | None
    fee_rate: float
    category: str
    leg_prices: list[float]


def build_universe(limit: int, per_stratum: int) -> list[dict]:
    """Stratified universe from /sampling-markets (returns ~1000 live markets).

    The pilot drew from the head of /markets and came back 100% politics, which
    is unrepresentative (prereg Addendum 4, Finding 4). This stratifies across
    fee categories so every fee regime — crucially the 0% geopolitics one — is
    represented rather than whichever category happens to sort first.
    """
    try:
        pool = get(f"{CLOB}/sampling-markets", timeout=40).get("data", [])
    except Exception as e:
        print(f"[universe] sampling-markets failed: {e}")
        return []

    buckets: dict[str, list[dict]] = {}
    for m in pool:
        if not (m.get("enable_order_book") and m.get("active")
                and not m.get("closed") and m.get("accepting_orders")):
            continue
        if len(m.get("tokens") or []) < 2:
            continue
        cat, _ = category_of(m)
        buckets.setdefault(cat, []).append(m)

    out: list[dict] = []
    for cat in sorted(buckets, key=lambda c: -len(buckets[c])):
        out.extend(buckets[cat][:per_stratum])
    print("[universe] strata: " +
          ", ".join(f"{c}={min(len(v), per_stratum)}/{len(v)}"
                    for c, v in sorted(buckets.items())))
    return out[:limit]


def category_of(market: dict) -> tuple[str, float]:
    """Map a market to its documented fee rate. Unknown -> most expensive."""
    blob = " ".join(str(market.get(k, "")) for k in
                    ("category", "tags", "question", "market_slug")).lower()
    for cat in _MATCH_ORDER:            # longest-first: geopolitics before politics
        if cat in blob:
            return cat, FEE_RATES[cat]
    return "unknown", FEE_RATE_UNKNOWN


_FEE_CACHE: dict[str, int] = {}


def base_fee_of(token_id: str) -> int | None:
    """CLOB's per-token base_fee. Observed values are exactly {0, 1000}.

    The UNIT of the nonzero value is NOT documented and is deliberately not
    guessed at here: it does not match the published category table (politics is
    0.04, which would be 400 in bps, yet 1000 is returned). It IS reliable as a
    zero/nonzero flag — every base_fee==0 market sampled was fee-free — so it is
    used ONLY to confirm the 0% stratum. Magnitude always comes from the
    documented category table.
    """
    if token_id in _FEE_CACHE:
        return _FEE_CACHE[token_id]
    try:
        v = int(get(f"{CLOB}/fee-rate?token_id={token_id}", timeout=15)["base_fee"])
    except Exception:
        return None
    _FEE_CACHE[token_id] = v
    return v


def books_batch(token_ids: list[str]) -> list[dict] | None:
    """POST /books — all legs in ONE request.

    Sequential GET /book gave a 0.406 s median two-leg fetch span (Addendum 4),
    which is the real intra-snapshot skew. A single batched request collapses
    that toward one round trip, which both tightens §5.3 atomicity and raises
    the achievable poll rate that §5.2 constrains R4 by.
    """
    body = json.dumps([{"token_id": t} for t in token_ids]).encode()
    req = urllib.request.Request(f"{CLOB}/books", data=body,
                                 headers={"Content-Type": "application/json",
                                          "User-Agent": "pm-gate/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            out = json.loads(r.read().decode())
    except Exception:
        return None
    if not isinstance(out, list) or len(out) != len(token_ids):
        return None
    by_id = {b.get("asset_id"): b for b in out}
    ordered = [by_id.get(t) for t in token_ids]
    return None if any(b is None for b in ordered) else ordered


def book_of(token_id: str) -> dict | None:
    try:
        return get(f"{CLOB}/book?token_id={token_id}")
    except Exception:
        return None


def observe_basket(basket_id: str, kind: str, legs: list[str],
                   category: str, rate: float, gas: int | None,
                   raw_sink=None) -> list[Observation]:
    """One basket, both directions, all frozen notionals.

    raw_sink: optional callable(ts, token_id, book) receiving the FULL raw
    book of every leg (--raw-books), so any observation can later be replayed
    level-by-level (see replay.py). Off by default; the observation schema is
    unchanged either way.
    """
    t0 = time.time()
    books = books_batch(legs)
    if books is None:                      # fall back to sequential, wider skew
        books = []
        for tid in legs:
            b = book_of(tid)
            if not b:
                return []                  # incomplete basket is discarded, not repaired
            books.append(b)
    if raw_sink is not None:
        raw_ts = time.time()
        for tid, b in zip(legs, books):
            raw_sink(raw_ts, tid, b)
    stamps = []
    for b in books:
        try:
            stamps.append(float(b.get("timestamp") or 0) / 1000.0)
        except (TypeError, ValueError):
            stamps.append(0.0)
    span = time.time() - t0
    live = [s for s in stamps if s > 0]
    skew = (max(live) - min(live)) if len(live) > 1 else 0.0

    ts = time.time()
    iso = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(ts)) + local_offset()
    obs = []
    for notional in NOTIONALS:
        for side in ("buy_all", "sell_all"):
            if side == "sell_all" and kind != "binary":
                # Minting a complete set is a binary CTF operation. Multi-outcome
                # neg-risk groups use a different adapter, so the sell-side bound
                # is NOT asserted for them here rather than asserted wrongly.
                continue
            key = "asks" if side == "buy_all" else "bids"
            prices, filled_all = [], True
            for b in books:
                vwap, filled, _ = sweep(b.get(key) or [], notional)
                if vwap <= 0 or filled < notional - 1e-6:
                    filled_all = False
                prices.append(vwap)
            if any(p <= 0 for p in prices):
                continue
            sum_price = sum(prices)
            fee_total = sum(fee_per_share(rate, p) for p in prices)
            # buy_all: pay Σp + fees, receive exactly 1.  sell_all: receive Σp − fees, pay 1.
            edge = (1.0 - sum_price - fee_total) if side == "buy_all" \
                else (sum_price - fee_total - 1.0)
            obs.append(Observation(
                ts=ts, iso=iso, basket_id=basket_id, kind=kind, n_legs=len(legs),
                side=side, notional=notional, sum_price=round(sum_price, 6),
                fee_total=round(fee_total, 6), edge=round(edge, 6),
                fully_filled=filled_all, book_ts_skew_s=round(skew, 3),
                fetch_span_s=round(span, 3), gas_price_wei=gas, fee_rate=rate,
                category=category, leg_prices=[round(p, 6) for p in prices],
            ))
    return obs


def heartbeat(path: Path, **fields) -> None:
    """Liveness-stamped progress file. Running-vs-stalled is judged by the
    heartbeat timestamp, never by the PID — a hung process keeps a live PID.
    Written atomically (tmp + replace) so a reader never sees a partial file."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        now = time.time()
        payload = {"heartbeat": now,
                   "heartbeat_iso": time.strftime("%Y-%m-%dT%H:%M:%S",
                                                  time.localtime(now)) + local_offset(),
                   **fields}
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        tmp.replace(path)
    except Exception:
        pass          # progress reporting must never take the collector down


def local_offset() -> str:
    off = -(time.altzone if time.daylight and time.localtime().tm_isdst else time.timezone)
    sign = "+" if off >= 0 else "-"
    return f"{sign}{abs(off)//3600:02d}:{(abs(off)%3600)//60:02d}"


def main() -> None:
    ap = argparse.ArgumentParser(description="H-PM coherence collector ($0, read-only)")
    ap.add_argument("--markets", type=int, default=60, help="tracked market count")
    ap.add_argument("--per-stratum", type=int, default=12, help="max markets per fee category")
    ap.add_argument("--rounds", type=int, default=1, help="snapshot rounds (0 = forever)")
    ap.add_argument("--interval", type=float, default=5.0, help="target seconds between rounds")
    ap.add_argument("--out", default="data/pm_gate/observations.jsonl")
    ap.add_argument("--raw-books", action="store_true",
                    help="also write full raw bids/asks per leg to "
                         "data/pm_gate/raw_books.jsonl (additive; default off)")
    ap.add_argument("--heartbeat", default=DEFAULT_HEARTBEAT,
                    help="liveness-stamped progress file")
    args = ap.parse_args()

    outp = Path(args.out)
    outp.parent.mkdir(parents=True, exist_ok=True)

    raw_sink = None
    raw_fh = None
    if args.raw_books:
        raw_path = outp.parent / "raw_books.jsonl"
        raw_fh = raw_path.open("a", encoding="utf-8")

        def raw_sink(ts: float, token_id: str, book: dict) -> None:
            raw_fh.write(json.dumps({
                "ts": ts, "token_id": token_id,
                "bids": book.get("bids") or [],
                "asks": book.get("asks") or [],
            }) + "\n")

    print(f"[universe] building (limit={args.markets}, per_stratum={args.per_stratum}) ...")
    universe = build_universe(args.markets, args.per_stratum)
    print(f"[universe] {len(universe)} tracked markets")
    if not universe:
        print("[universe] EMPTY — aborting rather than reporting a clean run on no data")
        return

    # The per-token API is authoritative for whether a market charges fees AT ALL,
    # in BOTH directions. String matching alone is not safe here: of 12 markets whose
    # text matched "geopolitics", only 6 were actually fee-free. Trusting the string
    # would assign rate 0.0 to a fee-charging market and MANUFACTURE violations —
    # the one error direction this gate must never make.
    zeroed = unpriced = 0
    for m in universe:
        toks = [t["token_id"] for t in m.get("tokens", []) if t.get("token_id")]
        bf = base_fee_of(toks[0]) if toks else None
        m["_base_fee"] = bf
        if bf == 0:
            m["_fee_zero_confirmed"] = True
            zeroed += 1
        elif bf is not None and bf > 0 and category_of(m)[1] == 0.0:
            # Text says fee-free, API says it charges. API wins; fall back to the
            # most expensive documented rate since the true category is unknown.
            m["_fee_forced_nonzero"] = True
            unpriced += 1
    print(f"[universe] {zeroed} API-confirmed fee-free (base_fee == 0); "
          f"{unpriced} text-said-free but API says charging -> forced to "
          f"{FEE_RATE_UNKNOWN}")

    hb = Path(args.heartbeat)
    started = time.time()
    tot_obs = tot_viol = 0

    rnd = 0
    while args.rounds == 0 or rnd < args.rounds:
        rnd += 1
        r_start = time.time()
        gas = gas_price_wei()
        n_obs = n_viol = 0
        with outp.open("a", encoding="utf-8") as fh:
            for m in universe:
                cat, rate = category_of(m)
                if m.get("_fee_zero_confirmed"):
                    cat, rate = f"{cat}|fee0", 0.0     # API-confirmed fee-free stratum
                elif m.get("_fee_forced_nonzero"):
                    cat, rate = f"{cat}|forced", FEE_RATE_UNKNOWN
                toks = [t["token_id"] for t in m.get("tokens", []) if t.get("token_id")]
                if len(toks) < 2:
                    continue
                for o in observe_basket(m.get("condition_id", "?"), "binary",
                                        toks[:2], cat, rate, gas,
                                        raw_sink=raw_sink):
                    fh.write(json.dumps(asdict(o)) + "\n")
                    n_obs += 1
                    if o.edge > 0 and o.fully_filled:
                        n_viol += 1
                        print(f"  [VIOLATION] {o.basket_id[:14]} {o.side} "
                              f"S=${o.notional:.0f} edge={o.edge:+.5f} "
                              f"legs={o.leg_prices} fee={o.fee_total:.5f}")
        elapsed = time.time() - r_start
        tot_obs += n_obs
        tot_viol += n_viol
        gas_txt = f"{gas/1e9:.1f} gwei" if gas else "n/a"
        print(f"[round {rnd}] {n_obs} obs, {n_viol} viol, "
              f"{elapsed:.1f}s achieved-interval, gas={gas_txt}", flush=True)
        heartbeat(hb, job="pm_gate_collect", pid=os.getpid(), machine=MACHINE,
                  started=started, round=rnd, rounds_target=args.rounds,
                  markets=len(universe), obs_total=tot_obs, violations_total=tot_viol,
                  achieved_interval_s=round(elapsed, 2), gas_price_wei=gas,
                  out=str(outp), status="running")
        if args.rounds == 0 or rnd < args.rounds:
            time.sleep(max(0.0, args.interval - elapsed))

    heartbeat(hb, job="pm_gate_collect", pid=os.getpid(), machine=MACHINE,
              started=started, round=rnd, rounds_target=args.rounds,
              markets=len(universe), obs_total=tot_obs, violations_total=tot_viol,
              out=str(outp), status="done")

    if raw_fh is not None:
        raw_fh.close()
        print(f"[done] raw books appended to {outp.parent / 'raw_books.jsonl'}")
    print(f"[done] appended to {outp}")


if __name__ == "__main__":
    main()
