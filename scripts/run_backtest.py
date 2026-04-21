"""Run a backtest against Alpaca historical bars.

Example:
    python scripts/run_backtest.py --strategy sma_crossover --symbols SPY --start 2024-01-01 --end 2024-06-01
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

# Make `src/` importable without requiring `pip install -e .`
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

import yaml

from alpaca_bot.backtest.engine import run_backtest
from alpaca_bot.data.bars import get_bars
from alpaca_bot.strategies.registry import get_strategy
from alpaca_bot.utils.logging import setup_logging


def _load_strategy_config(name: str) -> dict:
    path = ROOT / "configs" / "strategies" / f"{name}.yaml"
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def main() -> int:
    setup_logging()
    ap = argparse.ArgumentParser()
    ap.add_argument("--strategy", required=True)
    ap.add_argument("--symbols", default=None, help="Comma-separated, overrides yaml")
    ap.add_argument("--start", required=True, help="YYYY-MM-DD")
    ap.add_argument("--end", required=True, help="YYYY-MM-DD")
    ap.add_argument("--timeframe", default=None)
    ap.add_argument("--asset-class", default=None, choices=["equity", "crypto"])
    ap.add_argument("--cash", type=float, default=100_000.0)
    args = ap.parse_args()

    cfg = _load_strategy_config(args.strategy)
    symbols = (args.symbols.split(",") if args.symbols else cfg.get("symbols", []))
    if not symbols:
        print("No symbols provided (use --symbols or yaml).", file=sys.stderr)
        return 2

    timeframe = args.timeframe or cfg.get("timeframe", "1Day")
    asset_class = args.asset_class or cfg.get("params", {}).get("asset_class", "equity")

    StrategyCls = get_strategy(args.strategy)
    strategy = StrategyCls(params=cfg.get("params", {}))

    bars = get_bars(
        symbols=symbols,
        timeframe=timeframe,
        start=datetime.fromisoformat(args.start),
        end=datetime.fromisoformat(args.end),
        asset_class=asset_class,
    )
    if bars.empty:
        print("No bars returned for the requested window.", file=sys.stderr)
        return 1

    result = run_backtest(strategy, bars, starting_cash=args.cash, asset_class=asset_class)

    print("\n=== Backtest results ===")
    for k, v in result.stats.items():
        if isinstance(v, float):
            print(f"  {k:>15}: {v:,.4f}")
        else:
            print(f"  {k:>15}: {v}")
    print(f"  {'orders':>15}: {len(result.orders)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
