import sqlite3
from datetime import datetime, timedelta

from cryptopulse.models import PricePoint
from cryptopulse.storage import PriceStorage


# --------------------------------------------------
# test_latest_returns_none_when_no_data
# --------------------------------------------------


def test_latest_returns_none_when_no_data(tmp_path):
    storage = PriceStorage(str(tmp_path / "test.db"))

    assert storage.latest("bitcoin") is None


# --------------------------------------------------
# test_save_and_latest
# --------------------------------------------------


def test_save_and_latest(tmp_path):
    storage = PriceStorage(str(tmp_path / "test.db"))
    point = PricePoint(coin_id="bitcoin", price_usd=65000.0, fetched_at=datetime.now())

    storage.save([point])
    latest = storage.latest("bitcoin")

    assert latest.coin_id == "bitcoin"
    assert latest.price_usd == 65000.0


# --------------------------------------------------
# test_history_orders_most_recent_first_and_respects_limit
# --------------------------------------------------


def test_history_orders_most_recent_first_and_respects_limit(tmp_path):
    storage = PriceStorage(str(tmp_path / "test.db"))
    now = datetime.now()

    storage.save([PricePoint("bitcoin", 60000.0, now - timedelta(minutes=2))])
    storage.save([PricePoint("bitcoin", 61000.0, now - timedelta(minutes=1))])
    storage.save([PricePoint("bitcoin", 62000.0, now)])

    history = storage.history("bitcoin", limit=2)

    assert len(history) == 2
    assert history[0].price_usd == 62000.0
    assert history[1].price_usd == 61000.0


# --------------------------------------------------
# test_each_operation_closes_its_connection
# --------------------------------------------------


def test_each_operation_closes_its_connection(tmp_path, monkeypatch):
    close_calls = []
    original_connect = sqlite3.connect

    class TrackingConnection(sqlite3.Connection):
        def close(self):
            close_calls.append(self)
            super().close()

    def tracking_connect(*args, **kwargs):
        kwargs["factory"] = TrackingConnection
        return original_connect(*args, **kwargs)

    monkeypatch.setattr(sqlite3, "connect", tracking_connect)

    storage = PriceStorage(str(tmp_path / "test.db"))  # 1 connection (create table)
    storage.save([PricePoint("bitcoin", 65000.0, datetime.now())])  # 1 connection
    storage.latest("bitcoin")  # 1 connection

    assert len(close_calls) == 3
