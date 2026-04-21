from functools import lru_cache

from alpaca.trading.client import TradingClient

from config.settings import get_settings


@lru_cache
def get_trading_client() -> TradingClient:
    s = get_settings()
    return TradingClient(
        api_key=s.apca_api_key_id,
        secret_key=s.apca_api_secret_key,
        paper=s.is_paper,
    )
