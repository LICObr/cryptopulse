import sqlite3
from datetime import datetime

from cryptopulse.models import PricePoint

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS price_points (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    coin_id TEXT NOT NULL,
    price_usd REAL NOT NULL,
    fetched_at TEXT NOT NULL
)
"""


class PriceStorage:
    """Persists PricePoint history in SQLite. This is the only place in the
    codebase that knows about the database schema.
    """

    def __init__(self, db_path: str):
        self._db_path = db_path
        with sqlite3.connect(self._db_path) as conn:
            conn.execute(CREATE_TABLE_SQL)

    # --------------------------------------------------
    # save
    # --------------------------------------------------

    def save(self, points: list[PricePoint]) -> None:
        rows = [(p.coin_id, p.price_usd, p.fetched_at.isoformat()) for p in points]
        with sqlite3.connect(self._db_path) as conn:
            conn.executemany(
                "INSERT INTO price_points (coin_id, price_usd, fetched_at) VALUES (?, ?, ?)",
                rows,
            )

    # --------------------------------------------------
    # latest
    # --------------------------------------------------

    def latest(self, coin_id: str) -> PricePoint | None:
        with sqlite3.connect(self._db_path) as conn:
            row = conn.execute(
                "SELECT coin_id, price_usd, fetched_at FROM price_points "
                "WHERE coin_id = ? ORDER BY fetched_at DESC LIMIT 1",
                (coin_id,),
            ).fetchone()

        if row is None:
            return None
        return _row_to_price_point(row)

    # --------------------------------------------------
    # history
    # --------------------------------------------------

    def history(self, coin_id: str, limit: int = 100) -> list[PricePoint]:
        with sqlite3.connect(self._db_path) as conn:
            rows = conn.execute(
                "SELECT coin_id, price_usd, fetched_at FROM price_points "
                "WHERE coin_id = ? ORDER BY fetched_at DESC LIMIT ?",
                (coin_id, limit),
            ).fetchall()

        return [_row_to_price_point(row) for row in rows]


# --------------------------------------------------
# _row_to_price_point
# --------------------------------------------------


def _row_to_price_point(row: tuple) -> PricePoint:
    coin_id, price_usd, fetched_at = row
    return PricePoint(coin_id=coin_id, price_usd=price_usd, fetched_at=datetime.fromisoformat(fetched_at))
