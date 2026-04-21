from functools import lru_cache

from alpaca.data.historical import (
    CryptoHistoricalDataClient,
    OptionHistoricalDataClient,
    StockHistoricalDataClient,
)

from config.settings import get_settings


@lru_cache
def get_stock_data_client() -> StockHistoricalDataClient:
    s = get_settings()
    return StockHistoricalDataClient(api_key=s.apca_api_key_id, secret_key=s.apca_api_secret_key)


@lru_cache
def get_crypto_data_client() -> CryptoHistoricalDataClient:
    # Crypto data is accessible without keys, but we pass them for higher limits.
    s = get_settings()
    return CryptoHistoricalDataClient(api_key=s.apca_api_key_id, secret_key=s.apca_api_secret_key)


@lru_cache
def get_option_data_client() -> OptionHistoricalDataClient:
    s = get_settings()
    return OptionHistoricalDataClient(api_key=s.apca_api_key_id, secret_key=s.apca_api_secret_key)


def get_data_client(asset_class: str):
    """Dispatch a historical data client by asset class."""
    match asset_class:
        case "equity":
            return get_stock_data_client()
        case "crypto":
            return get_crypto_data_client()
        case "option":
            return get_option_data_client()
        case _:
            raise ValueError(f"Unknown asset_class: {asset_class}")
