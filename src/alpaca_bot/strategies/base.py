from __future__ import annotations

from abc import ABC, abstractmethod
from collections import defaultdict, deque
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Deque

import pandas as pd

from .signal import Signal


@dataclass
class Bar:
    symbol: str
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float
    asset_class: str = "equity"


@dataclass
class Context:
    """Passed to every strategy callback. Same shape in backtest and live."""
    clock: datetime
    portfolio: Any  # Portfolio or live position snapshot
    params: dict = field(default_factory=dict)
    _history: dict[str, Deque[Bar]] = field(default_factory=lambda: defaultdict(lambda: deque(maxlen=512)))

    def record(self, bar: Bar) -> None:
        self._history[bar.symbol].append(bar)

    def history(self, symbol: str, n: int) -> list[Bar]:
        h = self._history.get(symbol)
        if not h:
            return []
        return list(h)[-n:]

    def closes(self, symbol: str, n: int) -> pd.Series:
        bars = self.history(symbol, n)
        return pd.Series([b.close for b in bars], index=[b.timestamp for b in bars])


class Strategy(ABC):
    """Subclass this. Implement on_bar. Optionally override on_start/on_stop."""

    name: str = "strategy"

    def __init__(self, params: dict | None = None):
        self.params = params or {}

    def on_start(self, ctx: Context) -> None:  # pragma: no cover - default no-op
        pass

    @abstractmethod
    def on_bar(self, ctx: Context, bar: Bar) -> list[Signal]:
        ...

    def on_stop(self, ctx: Context) -> None:  # pragma: no cover - default no-op
        pass
