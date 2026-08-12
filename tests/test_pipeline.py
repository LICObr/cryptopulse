from datetime import datetime

from cryptopulse.models import PricePoint
from cryptopulse.pipeline import PricePipeline
from cryptopulse.storage import PriceStorage


class FakeClient:
    def __init__(self, points: list[PricePoint]):
        self._points = points

    def fetch_prices(self, coin_ids: list[str]) -> list[PricePoint]:
        return self._points


# --------------------------------------------------
# test_run_fetches_and_persists_points
# --------------------------------------------------


def test_run_fetches_and_persists_points(tmp_path):
    points = [PricePoint("bitcoin", 65000.0, datetime.now())]
    client = FakeClient(points)
    storage = PriceStorage(str(tmp_path / "test.db"))
    pipeline = PricePipeline(client, storage)

    result = pipeline.run(["bitcoin"])

    assert result == points
    assert storage.latest("bitcoin").price_usd == 65000.0
