from alpaca_bot.execution.portfolio import Portfolio


def test_apply_fill_open_and_close():
    pf = Portfolio(cash=10_000.0)
    pf.apply_fill("AAPL", "buy", 10, 100.0)
    assert pf.cash == 9_000.0
    assert pf.qty_for("AAPL") == 10
    assert pf.positions["AAPL"].avg_price == 100.0

    pf.apply_fill("AAPL", "sell", 10, 110.0)
    assert pf.qty_for("AAPL") == 0
    assert pf.cash == 10_100.0  # +100 pnl


def test_mark_to_market():
    pf = Portfolio(cash=5_000.0)
    pf.apply_fill("AAPL", "buy", 5, 100.0)
    mv = pf.mark_to_market({"AAPL": 120.0})
    assert mv == 5_000.0 - 500.0 + 5 * 120.0
