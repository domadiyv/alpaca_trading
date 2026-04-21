import pytest

from alpaca_bot.strategies.signal import Signal


def test_requires_qty_xor_notional():
    with pytest.raises(ValueError):
        Signal(symbol="AAPL", side="buy")
    with pytest.raises(ValueError):
        Signal(symbol="AAPL", side="buy", qty=1, notional=100)


def test_limit_requires_price():
    with pytest.raises(ValueError):
        Signal(symbol="AAPL", side="buy", qty=1, order_type="limit")


def test_ok():
    s = Signal(symbol="AAPL", side="buy", qty=1)
    assert s.order_type == "market"
    assert s.asset_class == "equity"
