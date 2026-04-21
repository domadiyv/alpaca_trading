"""Run a strategy against Alpaca paper trading.

Example:
    python scripts/run_paper.py --strategy sma_crossover --once
    python scripts/run_paper.py --strategy sma_crossover --interval 60
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

import yaml

from alpaca_bot.runner.scheduler import LiveRunner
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
    ap.add_argument("--symbols", default=None)
    ap.add_argument("--timeframe", default=None)
    ap.add_argument("--asset-class", default=None, choices=["equity", "crypto"])
    ap.add_argument("--interval", type=int, default=60, help="Tick interval seconds when looping")
    ap.add_argument("--once", action="store_true", help="Run one tick and exit")
    args = ap.parse_args()

    cfg = _load_strategy_config(args.strategy)
    symbols = (args.symbols.split(",") if args.symbols else cfg.get("symbols", []))
    if not symbols:
        print("No symbols provided.", file=sys.stderr)
        return 2
    timeframe = args.timeframe or cfg.get("timeframe", "1Min")
    asset_class = args.asset_class or cfg.get("params", {}).get("asset_class", "equity")

    StrategyCls = get_strategy(args.strategy)
    strategy = StrategyCls(params=cfg.get("params", {}))

    runner = LiveRunner(
        strategy=strategy,
        symbols=symbols,
        timeframe=timeframe,
        asset_class=asset_class,
    )

    if args.once:
        runner.run_once()
    else:
        runner.run_forever(seconds=args.interval)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
