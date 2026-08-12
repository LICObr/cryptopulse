from cryptopulse.client import CoinGeckoClient


class FakeResponse:
    def __init__(self, payload: dict):
        self._payload = payload

    def raise_for_status(self) -> None:
        pass

    def json(self) -> dict:
        return self._payload


class FakeSession:
    def __init__(self, payload: dict):
        self._payload = payload
        self.last_params = None

    def get(self, url, params=None, timeout=None):
        self.last_params = params
        return FakeResponse(self._payload)


# --------------------------------------------------
# test_fetch_prices_returns_price_points
# --------------------------------------------------


def test_fetch_prices_returns_price_points():
    session = FakeSession({"bitcoin": {"usd": 65000.5}, "ethereum": {"usd": 3200.1}})
    client = CoinGeckoClient(session=session)

    points = client.fetch_prices(["bitcoin", "ethereum"])

    assert len(points) == 2
    assert points[0].coin_id == "bitcoin"
    assert points[0].price_usd == 65000.5
    assert points[1].coin_id == "ethereum"


# --------------------------------------------------
# test_fetch_prices_skips_coins_missing_from_response
# --------------------------------------------------


def test_fetch_prices_skips_coins_missing_from_response():
    session = FakeSession({"bitcoin": {"usd": 65000.5}})
    client = CoinGeckoClient(session=session)

    points = client.fetch_prices(["bitcoin", "unknown-coin"])

    assert len(points) == 1
    assert points[0].coin_id == "bitcoin"


# --------------------------------------------------
# test_fetch_prices_sends_expected_params
# --------------------------------------------------


def test_fetch_prices_sends_expected_params():
    session = FakeSession({"bitcoin": {"usd": 1}})
    client = CoinGeckoClient(session=session)

    client.fetch_prices(["bitcoin"])

    assert session.last_params == {"ids": "bitcoin", "vs_currencies": "usd"}
