import time
from datetime import datetime

from cryptopulse.pipeline import PricePipeline


# --------------------------------------------------
# run_forever
# --------------------------------------------------


def run_forever(pipeline: PricePipeline, coin_ids: list[str], interval_seconds: int) -> None:
    while True:
        timestamp = datetime.now().strftime("%H:%M:%S")
        try:
            points = pipeline.run(coin_ids)
            print(f"[{timestamp}] fetched {len(points)} price points")
        except Exception as exc:
            print(f"[{timestamp}] pipeline run failed: {exc}")

        time.sleep(interval_seconds)
