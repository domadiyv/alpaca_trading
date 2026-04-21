from ..base import Bar, Context, Strategy
from ..signal import Signal


class SmaCrossover(Strategy):
    """Go long when fast SMA crosses above slow SMA; flat when it crosses below.

    params:
      fast: int  (default 10)
      slow: int  (default 30)
      notional: float  (USD per entry, default 1000)
      asset_class: 'equity' | 'crypto' (default 'equity')
    """

    name = "sma_crossover"

    def on_bar(self, ctx: Context, bar: Bar) -> list[Signal]:
        fast_n = int(self.params.get("fast", 10))
        slow_n = int(self.params.get("slow", 30))
        notional = float(self.params.get("notional", 1000.0))
        asset_class = self.params.get("asset_class", bar.asset_class)

        ctx.record(bar)
        closes = ctx.closes(bar.symbol, slow_n + 1)
        if len(closes) < slow_n + 1:
            return []

        fast_prev = closes.iloc[-fast_n - 1:-1].mean()
        fast_now = closes.iloc[-fast_n:].mean()
        slow_prev = closes.iloc[-slow_n - 1:-1].mean()
        slow_now = closes.iloc[-slow_n:].mean()

        held = self._position_qty(ctx, bar.symbol)

        crossed_up = fast_prev <= slow_prev and fast_now > slow_now
        crossed_down = fast_prev >= slow_prev and fast_now < slow_now

        if crossed_up and held <= 0:
            return [Signal(symbol=bar.symbol, side="buy", notional=notional, asset_class=asset_class)]
        if crossed_down and held > 0:
            return [Signal(symbol=bar.symbol, side="sell", qty=held, asset_class=asset_class)]
        return []

    @staticmethod
    def _position_qty(ctx: Context, symbol: str) -> float:
        pf = ctx.portfolio
        if pf is None:
            return 0.0
        getter = getattr(pf, "qty_for", None)
        return float(getter(symbol)) if getter else 0.0
