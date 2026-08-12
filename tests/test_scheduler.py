from cryptopulse.scheduler import run_forever


class FakePipeline:
    """Stands in for PricePipeline; run() either returns a fixed list or
    raises, driven by a list of behaviors consumed one per call.
    """

    def __init__(self, behaviors: list):
        self._behaviors = behaviors
        self.call_count = 0

    def run(self, coin_ids: list[str]):
        behavior = self._behaviors[self.call_count]
        self.call_count += 1
        if isinstance(behavior, Exception):
            raise behavior
        return behavior


# --------------------------------------------------
# test_run_forever_runs_pipeline_max_iterations_times
# --------------------------------------------------


def test_run_forever_runs_pipeline_max_iterations_times():
    pipeline = FakePipeline([[], [], []])

    run_forever(pipeline, ["bitcoin"], interval_seconds=1, max_iterations=3, sleep_fn=lambda _: None)

    assert pipeline.call_count == 3


# --------------------------------------------------
# test_run_forever_continues_after_pipeline_error
# --------------------------------------------------


def test_run_forever_continues_after_pipeline_error():
    pipeline = FakePipeline([RuntimeError("network down"), []])

    run_forever(pipeline, ["bitcoin"], interval_seconds=1, max_iterations=2, sleep_fn=lambda _: None)

    assert pipeline.call_count == 2


# --------------------------------------------------
# test_run_forever_sleeps_the_configured_interval_between_iterations
# --------------------------------------------------


def test_run_forever_sleeps_the_configured_interval_between_iterations():
    pipeline = FakePipeline([[], []])
    sleep_calls = []

    run_forever(pipeline, ["bitcoin"], interval_seconds=42, max_iterations=2, sleep_fn=sleep_calls.append)

    assert sleep_calls == [42, 42]
