"""Cross-validate pm_gate's hand-rolled sweep() against NautilusTrader's engine.

sweep() in collect.py computes every edge number the H-PM gate reports, so a
bug in it would silently fabricate or erase "violations". This script replays
live Polymarket L2 books through NautilusTrader's real matching engine
(BacktestEngine, venue book_type=L2_MBP) and requires the engine's average
fill price to agree with sweep() to within 0.5% — any larger disagreement
fails the run loudly (exit 1) rather than being averaged away.

Depth realism comes from feeding the actual book as an OrderBookDepth10
snapshot into an L2 venue. No FillModel is installed on purpose: it is a
probabilistic one-tick slippage model (and, with a one-sided book, its
simulation path rejects market orders outright — best_bid is None), while
this cross-check must be deterministic.

Read-only against Polymarket; everything else is local simulation. No keys,
no wallet, no real orders.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
import warnings
from dataclasses import dataclass, asdict
from pathlib import Path

from nautilus_trader.backtest.engine import BacktestEngine, BacktestEngineConfig
from nautilus_trader.common.config import LoggingConfig
from nautilus_trader.model.data import BookOrder, OrderBookDepth10
from nautilus_trader.model.enums import AccountType, BookType, OmsType, OrderSide
from nautilus_trader.model.identifiers import (
    InstrumentId, Symbol, TraderId, Venue,
)
from nautilus_trader.model.instruments import CurrencyPair
from nautilus_trader.model.objects import Currency, Money, Price, Quantity
from nautilus_trader.trading.strategy import Strategy, StrategyConfig

# collect.py's fetchers and sweep() are the code under test — import, never copy.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect import CLOB, NOTIONALS, book_of, get, sweep  # noqa: E402

VENUE = Venue("POLYMARKET")
USDC = Currency.from_str("USDC")
SIZE_PREC = 6            # shares are divisible well past collector precision
DEPTH = 10               # OrderBookDepth10 is exactly 10 levels/side
REL_TOLERANCE = 0.005    # 0.5% — a real bug, not float noise, trips this

# Nautilus 1.231.0 emits this from engine.run(); noise, not signal.
warnings.filterwarnings("ignore", message="Timestamp.utcnow is deprecated")


@dataclass
class CrossCheck:
    ts: float
    token_id: str
    question: str
    tick_size: str
    notional: float
    vwap_ours: float
    filled_ours: float
    levels_used_ours: int
    vwap_nautilus: float
    shares_nautilus: float
    abs_diff: float
    rel_diff: float


class OneShotBuyConfig(StrategyConfig, frozen=True):
    instrument_id: InstrumentId
    quantity: float
    size_prec: int


class OneShotBuy(Strategy):
    """Submit one market buy the moment the book snapshot arrives, record fills."""

    def __init__(self, config: OneShotBuyConfig):
        super().__init__(config)
        self.fills: list[tuple[float, float]] = []
        self._sent = False

    def on_start(self) -> None:
        self.subscribe_order_book_depth(self.config.instrument_id)

    def on_order_book_depth(self, depth: OrderBookDepth10) -> None:
        # The exchange applies the snapshot before subscribers see it, so the
        # book this order meets is exactly the one in `depth`.
        if self._sent:
            return
        self._sent = True
        self.submit_order(self.order_factory.market(
            instrument_id=self.config.instrument_id,
            order_side=OrderSide.BUY,
            quantity=Quantity(self.config.quantity, self.config.size_prec),
        ))

    def on_order_filled(self, event) -> None:
        self.fills.append((float(event.last_px), float(event.last_qty)))


def tick_precision(tick_size: str) -> int:
    frac = tick_size.partition(".")[2]
    return len(frac.rstrip("0")) if frac else 0


def depth10_of(instrument_id: InstrumentId, book: dict,
               tick_prec: int, ts_ns: int) -> OrderBookDepth10:
    """Top-10 both sides, best-first, zero-padded — zeros are ignored levels.

    CRITICAL: the CLOB returns both sides best-LAST (asks descending, bids
    ascending), so reverse before truncating or the engine sweeps the worst
    prices first.
    """
    sides = {}
    for key, side in (("asks", OrderSide.SELL), ("bids", OrderSide.BUY)):
        orders = [BookOrder(side, Price(float(lv["price"]), tick_prec),
                            Quantity(float(lv["size"]), SIZE_PREC), 0)
                  for lv in reversed(book.get(key) or [])][:DEPTH]
        while len(orders) < DEPTH:
            orders.append(BookOrder(side, Price(0.0, tick_prec),
                                    Quantity(0.0, SIZE_PREC), 0))
        sides[key] = orders
    return OrderBookDepth10(
        instrument_id=instrument_id,
        bids=sides["bids"], asks=sides["asks"],
        bid_counts=[1] * DEPTH, ask_counts=[1] * DEPTH,
        flags=0, sequence=0, ts_event=ts_ns, ts_init=ts_ns,
    )


def nautilus_vwap(token_id: str, book: dict, shares: float) -> tuple[float, float]:
    """Replay one market buy of `shares` against the book; return (vwap, shares)."""
    tick_prec = tick_precision(str(book.get("tick_size", "0.001")))
    ts_ns = time.time_ns()
    instrument_id = InstrumentId(Symbol(f"PM-{token_id[:12]}"), VENUE)
    instrument = CurrencyPair(
        instrument_id=instrument_id, raw_symbol=instrument_id.symbol,
        base_currency=USDC, quote_currency=USDC,
        price_precision=tick_prec, size_precision=SIZE_PREC,
        price_increment=Price(10 ** -tick_prec, tick_prec),
        size_increment=Quantity(10 ** -SIZE_PREC, SIZE_PREC),
        ts_event=ts_ns, ts_init=ts_ns,
    )
    engine = BacktestEngine(BacktestEngineConfig(
        trader_id=TraderId("PMGATE-001"),
        logging=LoggingConfig(log_level="ERROR", bypass_logging=True),
    ))
    try:
        engine.add_venue(venue=VENUE, oms_type=OmsType.NETTING,
                         account_type=AccountType.CASH,
                         starting_balances=[Money(1_000_000_000, USDC)],
                         base_currency=None,
                         book_type=BookType.L2_MBP)
        engine.add_instrument(instrument)
        engine.add_data([depth10_of(instrument_id, book, tick_prec, ts_ns)])
        strategy = OneShotBuy(OneShotBuyConfig(
            instrument_id=instrument_id, quantity=shares, size_prec=SIZE_PREC))
        engine.add_strategy(strategy)
        engine.run()
    finally:
        engine.dispose()
    spent = sum(px * qty for px, qty in strategy.fills)
    filled = sum(qty for _, qty in strategy.fills)
    return (spent / filled if filled > 0 else 0.0), filled


def fetch_books(limit: int) -> list[tuple[dict, dict]]:
    """(market, book) pairs for the first `limit` tradable markets."""
    pool = get(f"{CLOB}/sampling-markets", timeout=40).get("data", [])
    out = []
    for m in pool:
        if len(out) >= limit:
            break
        if not (m.get("enable_order_book") and m.get("active")
                and not m.get("closed") and m.get("accepting_orders")):
            continue
        tokens = [t["token_id"] for t in m.get("tokens") or [] if t.get("token_id")]
        if not tokens:
            continue
        book = book_of(tokens[0])
        if not book or not book.get("asks"):
            continue
        out.append((m, book))
    return out


def crosscheck(token_id: str, question: str, book: dict,
               notional: float) -> CrossCheck | None:
    # Compare against the same depth the engine sees: top-10 in CLOB order
    # (sweep() reverses internally, so hand it best-last like the wire does).
    asks_top10 = list(reversed(book["asks"]))[:DEPTH]
    vwap_ours, filled, used = sweep(list(reversed(asks_top10)), notional)
    if vwap_ours <= 0 or filled <= 0:
        return None
    shares = filled / vwap_ours
    vwap_nt, shares_nt = nautilus_vwap(token_id, book, shares)
    abs_diff = abs(vwap_nt - vwap_ours)
    return CrossCheck(
        ts=time.time(), token_id=token_id,
        question=question[:80], tick_size=str(book.get("tick_size", "")),
        notional=notional,
        vwap_ours=round(vwap_ours, 8), filled_ours=round(filled, 4),
        levels_used_ours=used,
        vwap_nautilus=round(vwap_nt, 8), shares_nautilus=round(shares_nt, 4),
        abs_diff=round(abs_diff, 10),
        rel_diff=round(abs_diff / vwap_ours, 8),
    )


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Cross-validate sweep() against NautilusTrader matching")
    ap.add_argument("--markets", type=int, default=20, help="live books to replay")
    ap.add_argument("--out", default="data/pm_gate/replay_crosscheck.jsonl")
    args = ap.parse_args()

    outp = Path(args.out)
    outp.parent.mkdir(parents=True, exist_ok=True)

    print(f"[replay] fetching {args.markets} live books ...")
    pairs = fetch_books(args.markets)
    print(f"[replay] {len(pairs)} books with non-empty asks")
    if not pairs:
        print("[replay] NOTHING TO REPLAY — aborting, not reporting a clean pass")
        sys.exit(1)

    rows: list[CrossCheck] = []
    skipped = 0
    with outp.open("w", encoding="utf-8") as fh:
        for m, book in pairs:
            token_id = book.get("asset_id") or m["tokens"][0]["token_id"]
            question = m.get("question", "?")
            for notional in NOTIONALS:
                row = crosscheck(token_id, question, book, notional)
                if row is None:
                    skipped += 1
                    continue
                rows.append(row)
                fh.write(json.dumps(asdict(row)) + "\n")

    print(f"\n{'notional':>8} {'vwap_ours':>10} {'vwap_nt':>10} "
          f"{'abs_diff':>10} {'rel_diff':>9}  market")
    for r in rows:
        flag = "  <-- EXCEEDS 0.5%" if r.rel_diff > REL_TOLERANCE else ""
        print(f"{r.notional:>8.0f} {r.vwap_ours:>10.6f} {r.vwap_nautilus:>10.6f} "
              f"{r.abs_diff:>10.8f} {r.rel_diff:>9.6%}  {r.question[:44]}{flag}")

    if not rows:
        print(f"[replay] all books skipped ({skipped}) — no verdict possible")
        sys.exit(1)

    abs_diffs = [r.abs_diff for r in rows]
    worst = max(rows, key=lambda r: r.rel_diff)
    print(f"\n[summary] {len(rows)} cross-checks ({skipped} skipped), "
          f"max abs diff = {max(abs_diffs):.10f}, "
          f"median abs diff = {statistics.median(abs_diffs):.10f}")
    print(f"[summary] worst rel diff = {worst.rel_diff:.6%} "
          f"({worst.question[:50]}, S=${worst.notional:.0f})")
    print(f"[done] wrote {outp}")

    if worst.rel_diff > REL_TOLERANCE:
        print(f"[FAIL] relative discrepancy exceeds {REL_TOLERANCE:.1%} — "
              f"sweep() and the Nautilus engine disagree; one of them has a bug")
        sys.exit(1)
    print("[PASS] all discrepancies within 0.5%")


if __name__ == "__main__":
    main()
