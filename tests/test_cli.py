from datetime import datetime

from cryptopulse.cli import main
from cryptopulse.models import PricePoint
from cryptopulse.storage import PriceStorage


class FakeCoinGeckoClient:
    """Replaces the real HTTP client so CLI tests never hit the network."""

    def fetch_prices(self, coin_ids: list[str]) -> list[PricePoint]:
        return [PricePoint(coin_id=coin_id, price_usd=100.0, fetched_at=datetime.now()) for coin_id in coin_ids]


# --------------------------------------------------
# test_run_once_fetches_and_stores_prices
# --------------------------------------------------


def test_run_once_fetches_and_stores_prices(tmp_path, monkeypatch):
    monkeypatch.setattr("cryptopulse.cli.CoinGeckoClient", FakeCoinGeckoClient)
    db_path = str(tmp_path / "cli.db")

    main(["run-once", "--db", db_path, "--coins", "bitcoin"])

    stored = PriceStorage(db_path).latest("bitcoin")
    assert stored is not None
    assert stored.price_usd == 100.0


# --------------------------------------------------
# test_report_prints_latest_price
# --------------------------------------------------


def test_report_prints_latest_price(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr("cryptopulse.cli.CoinGeckoClient", FakeCoinGeckoClient)
    db_path = str(tmp_path / "cli.db")
    PriceStorage(db_path).save([PricePoint("bitcoin", 65000.0, datetime.now())])

    main(["report", "--db", db_path, "--coins", "bitcoin"])

    output = capsys.readouterr().out
    assert "bitcoin" in output
    assert "65,000.00" in output
