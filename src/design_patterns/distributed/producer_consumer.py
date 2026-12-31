"""Producer-Consumer (competing consumers).

Intent: decouple work production from processing with a bounded queue; several consumers pull
from it concurrently, the bound applies back-pressure to producers, and a sentinel per consumer
shuts the pool down cleanly.
"""

from __future__ import annotations

import queue
import threading
from collections import Counter

_STOP = object()


def run_pipeline(
    jobs: list[int], consumers: int = 3, capacity: int = 4
) -> tuple[list[int], Counter[str]]:
    work: queue.Queue[object] = queue.Queue(maxsize=capacity)
    results: list[int] = []
    per_worker: Counter[str] = Counter()
    lock = threading.Lock()

    def consumer(name: str) -> None:
        while True:
            item = work.get()
            try:
                if item is _STOP:
                    return
                assert isinstance(item, int)
                with lock:
                    results.append(item * item)
                    per_worker[name] += 1
            finally:
                work.task_done()

    workers = [threading.Thread(target=consumer, args=(f"worker-{i}",)) for i in range(consumers)]
    for w in workers:
        w.start()
    for job in jobs:
        work.put(job)  # blocks while the queue is full (back-pressure)
    for _ in workers:
        work.put(_STOP)
    for w in workers:
        w.join()
    return sorted(results), per_worker


def demo() -> list[str]:
    jobs = list(range(1, 21))
    results, per_worker = run_pipeline(jobs)
    return [
        f"processed {len(results)} jobs with a bounded queue of 4",
        f"sum of squares: {sum(results)} (expected {sum(j * j for j in jobs)})",
        f"3 competing consumers handled {sum(per_worker.values())} jobs in total",
    ]
