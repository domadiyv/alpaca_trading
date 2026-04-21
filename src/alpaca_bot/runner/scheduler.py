from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from apscheduler.schedulers.blocking import BlockingScheduler

from ..data.bars import get_bars
from ..execution.broker import AlpacaBroker
from ..risk.manager import RiskManager
from ..strategies.base import Bar, Context, Strategy

log = logging.getLogger(__name__)


class LiveRunner:
    """Fetch latest bars on a schedule, feed them to the strategy, route signals through risk to the broker.

    This is a minimal polling runner — swap for a websocket-based runner later.
    """

    def __init__(
        self,
        strategy: Strategy,
        symbols: list[str],
        timeframe: str = "1Min",
        asset_class: str = "equity",
        lookback_bars: int = 200,
        risk: RiskManager | None = None,
    ):
        self.strategy = strategy
        self.symbols = symbols
        self.timeframe = timeframe
        self.asset_class = asset_class
        self.lookback_bars = lookback_bars
        self.broker = AlpacaBroker()
        self.risk = risk or RiskManager()
        self._ctx = Context(clock=datetime.now(timezone.utc), portfolio=None, params=strategy.params)
        self._last_ts: dict[str, datetime] = {}

    def tick(self) -> None:
        now = datetime.now(timezone.utc)
        # Lookback window — generous to cover indicators.
        start = now - timedelta(minutes=self.lookback_bars * 5)
        df = get_bars(self.symbols, self.timeframe, start, now, asset_class=self.asset_class)
        if df.empty:
            log.info("no bars returned for tick")
            return

        self._ctx.clock = now
        # Refresh position view from the broker each tick (simple, correct).
        self._ctx.portfolio = _LivePortfolioView(self.broker)
        self.risk.reset_bar()

        for (sym, ts), row in df.iterrows():
            bar_ts = ts.to_pydatetime() if hasattr(ts, "to_pydatetime") else ts
            if self._last_ts.get(sym) and bar_ts <= self._last_ts[sym]:
                continue
            self._last_ts[sym] = bar_ts
            bar = Bar(
                symbol=sym,
                timestamp=bar_ts,
                open=float(row["open"]),
                high=float(row["high"]),
                low=float(row["low"]),
                close=float(row["close"]),
                volume=float(row["volume"]),
                asset_class=self.asset_class,
            )
            signals = self.strategy.on_bar(self._ctx, bar)
            for sig in signals:
                approved = self.risk.check(sig, reference_price=bar.close)
                if approved is None:
                    log.info("risk rejected signal %s", sig)
                    continue
                try:
                    order = self.broker.submit(approved)
                    log.info("submitted %s", order)
                except Exception as e:  # noqa: BLE001
                    log.exception("order submit failed: %s", e)

    def run_once(self) -> None:
        self.strategy.on_start(self._ctx)
        self.tick()
        self.strategy.on_stop(self._ctx)

    def run_forever(self, seconds: int = 60) -> None:
        self.strategy.on_start(self._ctx)
        sched = BlockingScheduler(timezone="UTC")
        sched.add_job(self.tick, "interval", seconds=seconds, next_run_time=datetime.now(timezone.utc))
        try:
            sched.start()
        finally:
            self.strategy.on_stop(self._ctx)


class _LivePortfolioView:
    """Thin adapter so strategies can call ctx.portfolio.qty_for(sym) against live Alpaca positions."""

    def __init__(self, broker: AlpacaBroker):
        try:
            self._positions = {p.symbol: float(p.qty) for p in broker.positions()}
        except Exception:  # noqa: BLE001
            self._positions = {}

    def qty_for(self, symbol: str) -> float:
        return self._positions.get(symbol, 0.0)
