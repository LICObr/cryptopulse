from cryptopulse.client import CoinGeckoClient
from cryptopulse.models import PricePoint
from cryptopulse.storage import PriceStorage


class PricePipeline:
    """Orchestrates one ETL cycle: fetch prices, then persist them.
    Depends only on the client and storage abstractions, so either can be
    swapped or faked in tests without touching this class.
    """

    def __init__(self, client: CoinGeckoClient, storage: PriceStorage):
        self._client = client
        self._storage = storage

    # --------------------------------------------------
    # run
    # --------------------------------------------------

    def run(self, coin_ids: list[str]) -> list[PricePoint]:
        points = self._client.fetch_prices(coin_ids)
        self._storage.save(points)
        return points
