"""Offline single-process timing of synthetic mock selection and FSRS scheduling."""

import json
import platform
import statistics
import time
from datetime import UTC, datetime
from importlib.metadata import version

from fsrs import Card, Rating, Scheduler

from classroom.domain.mock_exam import make_items


def measure(operation, count=1000):
    timings = []
    cpu = time.process_time()
    for _ in range(count):
        start = time.perf_counter_ns()
        operation()
        timings.append((time.perf_counter_ns() - start) / 1000)
    percentiles = statistics.quantiles(timings, n=100)
    return {
        "samples": count,
        "cpu_seconds": time.process_time() - cpu,
        "median_us": statistics.median(timings),
        "p95_us": percentiles[94],
        "p99_us": percentiles[98],
    }


if __name__ == "__main__":
    stamp = datetime(2026, 1, 1, tzinfo=UTC)
    scheduler = Scheduler(enable_fuzzing=False)
    card = Card(card_id=1, due=stamp)
    print(
        json.dumps(
            {
                "python": platform.python_version(),
                "platform": platform.system(),
                "fsrs": version("fsrs"),
                "new_card_good": measure(lambda: scheduler.review_card(card, Rating.Good, stamp)),
                "four_question_snapshot": measure(lambda: make_items(("ohms-law",), "mixed", 4)),
            },
            indent=2,
        )
    )
