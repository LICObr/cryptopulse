from dataclasses import dataclass

from cryptopulse.storage import PriceStorage


@dataclass
class CoinSummary:
    coin_id: str
    latest_price_usd: float
    change_percent: float | None


# --------------------------------------------------
# percent_change
# --------------------------------------------------


def percent_change(old_price: float, new_price: float) -> float | None:
    if old_price == 0:
        return None
    return ((new_price - old_price) / old_price) * 100


# --------------------------------------------------
# build_summary
# --------------------------------------------------


def build_summary(storage: PriceStorage, coin_id: str) -> CoinSummary | None:
    history = storage.history(coin_id, limit=2)
    if not history:
        return None

    latest = history[0]
    change_percent = None
    if len(history) >= 2:
        previous = history[1]
        change_percent = percent_change(previous.price_usd, latest.price_usd)

    return CoinSummary(coin_id=coin_id, latest_price_usd=latest.price_usd, change_percent=change_percent)


# --------------------------------------------------
# print_summary
# --------------------------------------------------


def print_summary(storage: PriceStorage, coin_ids: list[str]) -> None:
    for coin_id in coin_ids:
        summary = build_summary(storage, coin_id)
        if summary is None:
            print(f"{coin_id}: no data yet")
            continue

        change_text = "n/a" if summary.change_percent is None else f"{summary.change_percent:+.2f}%"
        print(f"{summary.coin_id:12s} ${summary.latest_price_usd:>12,.2f}  ({change_text})")
