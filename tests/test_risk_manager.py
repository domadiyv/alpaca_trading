from alpaca_bot.risk.manager import RiskLimits, RiskManager
from alpaca_bot.strategies.signal import Signal


def test_scales_down_oversized_notional():
    rm = RiskManager(RiskLimits(max_notional_per_order=1_000.0, max_orders_per_bar=10))
    sig = Signal(symbol="AAPL", side="buy", notional=5_000.0)
    out = rm.check(sig)
    assert out is not None
    assert out.notional == 1_000.0


def test_caps_orders_per_bar():
    rm = RiskManager(RiskLimits(max_orders_per_bar=1))
    sig = Signal(symbol="AAPL", side="buy", notional=100.0)
    assert rm.check(sig) is not None
    assert rm.check(sig) is None
    rm.reset_bar()
    assert rm.check(sig) is not None
