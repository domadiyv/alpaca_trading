from dataclasses import dataclass, field


@dataclass
class Position:
    symbol: str
    qty: float = 0.0
    avg_price: float = 0.0


@dataclass
class Portfolio:
    cash: float = 100_000.0
    positions: dict[str, Position] = field(default_factory=dict)
    equity_curve: list[tuple] = field(default_factory=list)  # (timestamp, equity)

    def qty_for(self, symbol: str) -> float:
        p = self.positions.get(symbol)
        return p.qty if p else 0.0

    def mark_to_market(self, prices: dict[str, float]) -> float:
        mv = self.cash
        for sym, pos in self.positions.items():
            mv += pos.qty * prices.get(sym, pos.avg_price)
        return mv

    def apply_fill(self, symbol: str, side: str, qty: float, price: float) -> None:
        pos = self.positions.setdefault(symbol, Position(symbol))
        signed = qty if side == "buy" else -qty
        cost = signed * price
        new_qty = pos.qty + signed

        if pos.qty == 0 or (pos.qty > 0) == (signed > 0):
            # opening or adding: weighted-avg price
            if new_qty != 0:
                pos.avg_price = (pos.avg_price * pos.qty + price * signed) / new_qty
        # reducing/closing: avg_price unchanged until qty hits 0
        if new_qty == 0:
            pos.avg_price = 0.0

        pos.qty = new_qty
        self.cash -= cost
        if pos.qty == 0:
            self.positions.pop(symbol, None)
