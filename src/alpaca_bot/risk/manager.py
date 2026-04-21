from __future__ import annotations

from dataclasses import dataclass

from ..strategies.signal import Signal


@dataclass
class RiskLimits:
    max_notional_per_order: float = 10_000.0
    max_position_notional: float = 25_000.0
    max_orders_per_bar: int = 5


class RiskManager:
    """Approve/deny signals before they reach the broker. Extend with more checks as needed."""

    def __init__(self, limits: RiskLimits | None = None):
        self.limits = limits or RiskLimits()
        self._orders_this_bar = 0

    def reset_bar(self) -> None:
        self._orders_this_bar = 0

    def check(self, signal: Signal, reference_price: float | None = None) -> Signal | None:
        if self._orders_this_bar >= self.limits.max_orders_per_bar:
            return None

        notional = signal.notional
        if notional is None and signal.qty is not None and reference_price is not None:
            notional = abs(signal.qty) * reference_price

        if notional is not None and notional > self.limits.max_notional_per_order:
            # Scale down rather than reject outright.
            scale = self.limits.max_notional_per_order / notional
            if signal.qty is not None:
                signal = Signal(**{**signal.__dict__, "qty": signal.qty * scale})
            elif signal.notional is not None:
                signal = Signal(**{**signal.__dict__, "notional": signal.notional * scale})

        self._orders_this_bar += 1
        return signal
