import sqlite3
from contextlib import contextmanager
from datetime import datetime
from typing import Iterator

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
        with self._connection() as conn:
            conn.execute(CREATE_TABLE_SQL)

    # --------------------------------------------------
    # _connection
    # --------------------------------------------------

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        # sqlite3.Connection's own context manager only commits/rolls back
        # the transaction — it does NOT close the connection. Without this
        # wrapper every save/latest/history call would leak a connection.
        conn = sqlite3.connect(self._db_path)
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    # --------------------------------------------------
    # save
    # --------------------------------------------------

    def save(self, points: list[PricePoint]) -> None:
        rows = [(p.coin_id, p.price_usd, p.fetched_at.isoformat()) for p in points]
        with self._connection() as conn:
            conn.executemany(
                "INSERT INTO price_points (coin_id, price_usd, fetched_at) VALUES (?, ?, ?)",
                rows,
            )

    # --------------------------------------------------
    # latest
    # --------------------------------------------------

    def latest(self, coin_id: str) -> PricePoint | None:
        with self._connection() as conn:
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
        with self._connection() as conn:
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
