import time
from datetime import datetime
from typing import Callable

from cryptopulse.pipeline import PricePipeline


# --------------------------------------------------
# run_forever
# --------------------------------------------------


def run_forever(
    pipeline: PricePipeline,
    coin_ids: list[str],
    interval_seconds: int,
    max_iterations: int | None = None,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> None:
    # max_iterations and sleep_fn only exist so tests can run this loop a
    # fixed number of times without actually sleeping; production code
    # never passes them and gets the original "run forever" behavior.
    iterations = 0
    while max_iterations is None or iterations < max_iterations:
        _run_once_and_log(pipeline, coin_ids)
        iterations += 1
        sleep_fn(interval_seconds)


# --------------------------------------------------
# _run_once_and_log
# --------------------------------------------------


def _run_once_and_log(pipeline: PricePipeline, coin_ids: list[str]) -> None:
    timestamp = datetime.now().strftime("%H:%M:%S")
    try:
        points = pipeline.run(coin_ids)
        print(f"[{timestamp}] fetched {len(points)} price points")
    except Exception as exc:
        print(f"[{timestamp}] pipeline run failed: {exc}")
