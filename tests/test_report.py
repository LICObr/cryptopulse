from datetime import datetime, timedelta

from cryptopulse.models import PricePoint
from cryptopulse.report import build_summary, percent_change
from cryptopulse.storage import PriceStorage


# --------------------------------------------------
# test_percent_change_positive
# --------------------------------------------------


def test_percent_change_positive():
    assert percent_change(100, 110) == 10.0


# --------------------------------------------------
# test_percent_change_negative
# --------------------------------------------------


def test_percent_change_negative():
    assert percent_change(100, 90) == -10.0


# --------------------------------------------------
# test_percent_change_returns_none_when_old_price_is_zero
# --------------------------------------------------


def test_percent_change_returns_none_when_old_price_is_zero():
    assert percent_change(0, 50) is None


# --------------------------------------------------
# test_build_summary_returns_none_when_no_data
# --------------------------------------------------


def test_build_summary_returns_none_when_no_data(tmp_path):
    storage = PriceStorage(str(tmp_path / "test.db"))

    assert build_summary(storage, "bitcoin") is None


# --------------------------------------------------
# test_build_summary_change_is_none_with_single_point
# --------------------------------------------------


def test_build_summary_change_is_none_with_single_point(tmp_path):
    storage = PriceStorage(str(tmp_path / "test.db"))
    storage.save([PricePoint("bitcoin", 65000.0, datetime.now())])

    summary = build_summary(storage, "bitcoin")

    assert summary.latest_price_usd == 65000.0
    assert summary.change_percent is None


# --------------------------------------------------
# test_build_summary_computes_change_with_two_points
# --------------------------------------------------


def test_build_summary_computes_change_with_two_points(tmp_path):
    storage = PriceStorage(str(tmp_path / "test.db"))
    now = datetime.now()
    storage.save([PricePoint("bitcoin", 60000.0, now - timedelta(minutes=1))])
    storage.save([PricePoint("bitcoin", 66000.0, now)])

    summary = build_summary(storage, "bitcoin")

    assert summary.latest_price_usd == 66000.0
    assert summary.change_percent == 10.0
