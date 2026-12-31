"""Bulkhead.

Intent: partition resources (threads, connections) per dependency, like the watertight
compartments of a ship, so a slow or overloaded dependency can only exhaust its own share.

Each ``Bulkhead`` admits at most ``max_concurrent`` calls; extra callers are rejected
immediately (or after ``max_wait``) instead of piling up.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


class BulkheadFullError(Exception):
    pass


class Bulkhead:
    def __init__(self, name: str, max_concurrent: int, max_wait: float = 0.0) -> None:
        self.name = name
        self._slots = threading.BoundedSemaphore(max_concurrent)
        self._max_wait = max_wait

    def call(self, fn: Callable[[], T]) -> T:
        acquired = (
            self._slots.acquire(timeout=self._max_wait)
            if self._max_wait > 0
            else self._slots.acquire(blocking=False)
        )
        if not acquired:
            raise BulkheadFullError(f"bulkhead '{self.name}' is full")
        try:
            return fn()
        finally:
            self._slots.release()


def demo() -> list[str]:
    reports = Bulkhead("reports", max_concurrent=2)
    payments = Bulkhead("payments", max_concurrent=2)
    release = threading.Event()
    started = threading.Barrier(3)
    results: list[str] = []
    lock = threading.Lock()

    def slow_report() -> str:
        started.wait()
        release.wait(timeout=2)
        return "report done"

    def worker(i: int) -> None:
        try:
            out = reports.call(slow_report)
        except BulkheadFullError as exc:
            out = str(exc)
        with lock:
            results.append(f"report request {i}: {out}")

    threads = [threading.Thread(target=worker, args=(i,)) for i in (1, 2)]
    for t in threads:
        t.start()
    started.wait()
    worker(3)
    payment = payments.call(lambda: "payment accepted")
    release.set()
    for t in threads:
        t.join()
    time.sleep(0)
    return [*sorted(results), f"payments still served while reports saturated: {payment}"]
