from datetime import datetime, timezone

import requests

from cryptopulse.models import PricePoint

COINGECKO_BASE_URL = "https://api.coingecko.com/api/v3"


class CoinGeckoClient:
    """Talks to the CoinGecko public API. The only piece of the codebase
    that knows about HTTP — everything else works with PricePoint objects.
    """

    def __init__(self, session: requests.Session | None = None):
        self._session = session or requests.Session()

    # --------------------------------------------------
    # fetch_prices
    # --------------------------------------------------

    def fetch_prices(self, coin_ids: list[str]) -> list[PricePoint]:
        response = self._session.get(
            f"{COINGECKO_BASE_URL}/simple/price",
            params={"ids": ",".join(coin_ids), "vs_currencies": "usd"},
            timeout=10,
        )
        response.raise_for_status()

        fetched_at = datetime.now(timezone.utc)
        payload = response.json()

        return [
            PricePoint(coin_id=coin_id, price_usd=payload[coin_id]["usd"], fetched_at=fetched_at)
            for coin_id in coin_ids
            if coin_id in payload
        ]
