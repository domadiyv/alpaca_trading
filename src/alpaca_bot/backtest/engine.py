from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from ..execution.broker import Order, SimBroker
from ..execution.portfolio import Portfolio
from ..risk.manager import RiskManager
from ..strategies.base import Bar, Context, Strategy


@dataclass
class BacktestResult:
    equity_curve: pd.Series
    orders: list[Order]
    final_portfolio: Portfolio
    stats: dict = field(default_factory=dict)


def _iter_bars(df: pd.DataFrame, asset_class: str):
    """Yield Bar objects from an alpaca-py multi-index DataFrame ordered by time."""
    flat = df.reset_index().sort_values("timestamp")
    for row in flat.itertuples(index=False):
        yield Bar(
            symbol=row.symbol,
            timestamp=pd.Timestamp(row.timestamp).to_pydatetime(),
            open=float(row.open),
            high=float(row.high),
            low=float(row.low),
            close=float(row.close),
            volume=float(row.volume),
            asset_class=asset_class,
        )


def run_backtest(
    strategy: Strategy,
    bars: pd.DataFrame,
    starting_cash: float = 100_000.0,
    asset_class: str = "equity",
    risk: RiskManager | None = None,
) -> BacktestResult:
    portfolio = Portfolio(cash=starting_cash)
    broker = SimBroker(portfolio)
    risk = risk or RiskManager()
    ctx = Context(clock=None, portfolio=portfolio, params=strategy.params)  # type: ignore[arg-type]

    strategy.on_start(ctx)

    equity_times: list = []
    equity_values: list[float] = []
    last_prices: dict[str, float] = {}

    for bar in _iter_bars(bars, asset_class):
        ctx.clock = bar.timestamp
        broker.set_price(bar.symbol, bar.close)
        last_prices[bar.symbol] = bar.close
        risk.reset_bar()

        signals = strategy.on_bar(ctx, bar)
        for sig in signals:
            approved = risk.check(sig, reference_price=bar.close)
            if approved is None:
                continue
            broker.submit(approved)

        equity_times.append(bar.timestamp)
        equity_values.append(portfolio.mark_to_market(last_prices))

    strategy.on_stop(ctx)

    equity = pd.Series(equity_values, index=pd.to_datetime(equity_times), name="equity")
    from .metrics import summarize
    stats = summarize(equity, starting_cash)
    return BacktestResult(equity_curve=equity, orders=broker._orders, final_portfolio=portfolio, stats=stats)
