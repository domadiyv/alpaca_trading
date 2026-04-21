from datetime import datetime
from typing import Iterable

import pandas as pd
from alpaca.data.requests import CryptoBarsRequest, StockBarsRequest
from alpaca.data.timeframe import TimeFrame, TimeFrameUnit

from ..clients.data import get_crypto_data_client, get_stock_data_client


def _parse_timeframe(tf: str) -> TimeFrame:
    """Accept '1Min', '5Min', '15Min', '1Hour', '1Day'."""
    mapping = {
        "1Min": TimeFrame(1, TimeFrameUnit.Minute),
        "5Min": TimeFrame(5, TimeFrameUnit.Minute),
        "15Min": TimeFrame(15, TimeFrameUnit.Minute),
        "1Hour": TimeFrame(1, TimeFrameUnit.Hour),
        "1Day": TimeFrame(1, TimeFrameUnit.Day),
    }
    if tf not in mapping:
        raise ValueError(f"Unsupported timeframe: {tf}. Use one of {list(mapping)}")
    return mapping[tf]


def get_bars(
    symbols: Iterable[str],
    timeframe: str,
    start: datetime,
    end: datetime,
    asset_class: str = "equity",
) -> pd.DataFrame:
    """Return a multi-index (symbol, timestamp) DataFrame of OHLCV bars."""
    symbols = list(symbols)
    tf = _parse_timeframe(timeframe)

    if asset_class == "equity":
        req = StockBarsRequest(symbol_or_symbols=symbols, timeframe=tf, start=start, end=end)
        resp = get_stock_data_client().get_stock_bars(req)
    elif asset_class == "crypto":
        req = CryptoBarsRequest(symbol_or_symbols=symbols, timeframe=tf, start=start, end=end)
        resp = get_crypto_data_client().get_crypto_bars(req)
    else:
        raise ValueError(f"Historical bars for asset_class={asset_class} not wired yet.")

    df = resp.df
    if df is None or df.empty:
        return pd.DataFrame()
    return df
