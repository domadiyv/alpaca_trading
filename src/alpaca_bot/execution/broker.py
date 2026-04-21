from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from alpaca.trading.enums import OrderSide, TimeInForce
from alpaca.trading.requests import LimitOrderRequest, MarketOrderRequest

from ..clients.trading import get_trading_client
from ..strategies.signal import Signal
from .portfolio import Portfolio


@dataclass
class Order:
    id: str
    symbol: str
    side: str
    qty: float | None
    notional: float | None
    status: str
    submitted_at: datetime


class Broker(Protocol):
    def submit(self, signal: Signal) -> Order: ...
    def positions(self) -> list: ...
    def cancel(self, order_id: str) -> None: ...


# ---------- Live (Alpaca) ----------

_SIDE_MAP = {"buy": OrderSide.BUY, "sell": OrderSide.SELL}
_TIF_MAP = {
    "day": TimeInForce.DAY,
    "gtc": TimeInForce.GTC,
    "ioc": TimeInForce.IOC,
    "fok": TimeInForce.FOK,
}


def _build_order_request(signal: Signal):
    side = _SIDE_MAP[signal.side]
    tif = _TIF_MAP[signal.time_in_force]
    # Crypto requires GTC; coerce defensively.
    if signal.asset_class == "crypto" and tif == TimeInForce.DAY:
        tif = TimeInForce.GTC

    common = dict(
        symbol=signal.symbol,
        side=side,
        time_in_force=tif,
        qty=signal.qty,
        notional=signal.notional,
        client_order_id=signal.client_order_id,
    )
    if signal.order_type == "market":
        return MarketOrderRequest(**common)
    return LimitOrderRequest(**common, limit_price=signal.limit_price)


class AlpacaBroker:
    """Live broker backed by Alpaca TradingClient. Uses paper or live per settings."""

    def __init__(self):
        self.client = get_trading_client()

    def submit(self, signal: Signal) -> Order:
        req = _build_order_request(signal)
        resp = self.client.submit_order(req)
        return Order(
            id=str(resp.id),
            symbol=resp.symbol,
            side=str(resp.side.value) if hasattr(resp.side, "value") else str(resp.side),
            qty=float(resp.qty) if resp.qty is not None else None,
            notional=float(resp.notional) if resp.notional is not None else None,
            status=str(resp.status),
            submitted_at=resp.submitted_at or datetime.utcnow(),
        )

    def positions(self) -> list:
        return self.client.get_all_positions()

    def cancel(self, order_id: str) -> None:
        self.client.cancel_order_by_id(order_id)


# ---------- Simulated (backtest) ----------

class SimBroker:
    """In-memory broker for backtests. Fills at the provided price immediately."""

    def __init__(self, portfolio: Portfolio):
        self.portfolio = portfolio
        self._last_price: dict[str, float] = {}
        self._orders: list[Order] = []

    def set_price(self, symbol: str, price: float) -> None:
        self._last_price[symbol] = price

    def submit(self, signal: Signal) -> Order:
        price = self._last_price.get(signal.symbol)
        if price is None:
            raise RuntimeError(f"No reference price for {signal.symbol} — call set_price() first.")

        if signal.qty is not None:
            qty = float(signal.qty)
        else:
            qty = float(signal.notional) / price

        self.portfolio.apply_fill(signal.symbol, signal.side, qty, price)
        order = Order(
            id=str(uuid.uuid4()),
            symbol=signal.symbol,
            side=signal.side,
            qty=qty,
            notional=signal.notional,
            status="filled",
            submitted_at=datetime.utcnow(),
        )
        self._orders.append(order)
        return order

    def positions(self) -> list:
        return list(self.portfolio.positions.values())

    def cancel(self, order_id: str) -> None:
        # No-op in sim; orders fill immediately.
        return
