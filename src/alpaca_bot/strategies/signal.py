from dataclasses import dataclass
from typing import Literal, Optional

Side = Literal["buy", "sell"]
OrderType = Literal["market", "limit"]
AssetClass = Literal["equity", "crypto", "option"]
TimeInForce = Literal["day", "gtc", "ioc", "fok"]


@dataclass(frozen=True)
class Signal:
    symbol: str
    side: Side
    asset_class: AssetClass = "equity"
    qty: Optional[float] = None
    notional: Optional[float] = None
    order_type: OrderType = "market"
    limit_price: Optional[float] = None
    time_in_force: TimeInForce = "day"
    client_order_id: Optional[str] = None

    def __post_init__(self):
        if (self.qty is None) == (self.notional is None):
            raise ValueError("Signal must specify exactly one of qty or notional.")
        if self.order_type == "limit" and self.limit_price is None:
            raise ValueError("limit order requires limit_price")
