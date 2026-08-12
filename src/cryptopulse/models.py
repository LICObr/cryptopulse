from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class PricePoint:
    """A single price observation for one coin at one point in time."""

    coin_id: str
    price_usd: float
    fetched_at: datetime
