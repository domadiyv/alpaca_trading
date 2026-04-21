from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from alpaca_bot.backtest.engine import run_backtest
from alpaca_bot.strategies.examples.sma_crossover import SmaCrossover


def _synthetic_bars(symbol: str = "TEST", n: int = 120) -> pd.DataFrame:
    """A sine-wave price series guaranteed to produce SMA crossovers."""
    t0 = datetime(2024, 1, 1)
    idx_ts = [t0 + timedelta(days=i) for i in range(n)]
    x = np.linspace(0, 6 * np.pi, n)
    price = 100 + 10 * np.sin(x)
    df = pd.DataFrame(
        {
            "open": price,
            "high": price + 0.5,
            "low": price - 0.5,
            "close": price,
            "volume": 1_000_000,
            "symbol": symbol,
            "timestamp": idx_ts,
        }
    )
    return df.set_index(["symbol", "timestamp"])


def test_sma_crossover_runs_and_produces_orders():
    bars = _synthetic_bars()
    strat = SmaCrossover(params={"fast": 5, "slow": 20, "notional": 1_000})
    result = run_backtest(strat, bars, starting_cash=10_000.0)

    assert result.stats["bars"] > 0
    assert len(result.orders) > 0
    assert "total_return" in result.stats
    assert "sharpe" in result.stats
    assert "max_drawdown" in result.stats


def test_equity_curve_starts_near_cash():
    bars = _synthetic_bars()
    strat = SmaCrossover(params={"fast": 5, "slow": 20, "notional": 500})
    result = run_backtest(strat, bars, starting_cash=10_000.0)
    assert abs(result.equity_curve.iloc[0] - 10_000.0) < 1_000.0
