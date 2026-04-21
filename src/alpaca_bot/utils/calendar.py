from datetime import datetime, timezone

from ..clients.trading import get_trading_client


def is_market_open() -> bool:
    """Check NYSE open state via Alpaca. Crypto trading is 24/7 — don't gate crypto on this."""
    try:
        clock = get_trading_client().get_clock()
        return bool(clock.is_open)
    except Exception:
        # Fall back to a naive weekday/hour check if the API is unreachable.
        now = datetime.now(timezone.utc)
        return now.weekday() < 5 and 13 <= now.hour < 20
