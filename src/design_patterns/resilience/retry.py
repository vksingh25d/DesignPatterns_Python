"""Retry with exponential backoff and jitter.

Intent: transparently retry operations that fail for transient reasons, waiting longer between
attempts (``base_delay * 2**attempt``, capped, with random jitter) so a struggling dependency
isn't hammered. Only exceptions listed in ``retry_on`` are retried.
"""

from __future__ import annotations

import functools
import random
import time
from collections.abc import Callable
from typing import ParamSpec, TypeVar

P = ParamSpec("P")
T = TypeVar("T")


def backoff_delays(
    attempts: int, base_delay: float, max_delay: float, jitter: float, rng: random.Random
) -> list[float]:
    return [
        min(max_delay, base_delay * 2**i) * (1 + rng.uniform(-jitter, jitter))
        for i in range(attempts - 1)
    ]


def retry(
    attempts: int = 3,
    base_delay: float = 0.1,
    max_delay: float = 5.0,
    jitter: float = 0.2,
    retry_on: tuple[type[BaseException], ...] = (ConnectionError, TimeoutError),
    sleep: Callable[[float], None] = time.sleep,
    rng: random.Random | None = None,
) -> Callable[[Callable[P, T]], Callable[P, T]]:
    if attempts < 1:
        raise ValueError("attempts must be >= 1")
    rng = rng or random.Random()

    def decorator(fn: Callable[P, T]) -> Callable[P, T]:
        @functools.wraps(fn)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            delays = backoff_delays(attempts, base_delay, max_delay, jitter, rng)
            for delay in delays:
                try:
                    return fn(*args, **kwargs)
                except retry_on:
                    sleep(delay)
            return fn(*args, **kwargs)

        return wrapper

    return decorator


def demo() -> list[str]:
    calls: list[str] = []
    waits: list[float] = []

    @retry(attempts=4, base_delay=0.5, sleep=waits.append, rng=random.Random(7))
    def fetch_rates() -> str:
        calls.append("call")
        if len(calls) < 3:
            raise ConnectionError("upstream reset the connection")
        return "GBP/USD=1.27"

    result = fetch_rates()
    lines = [f"result after {len(calls)} calls: {result}"]
    lines.append("waits between attempts: " + ", ".join(f"{w:.2f}s" for w in waits))

    @retry(attempts=3, sleep=lambda _: None)
    def bad_request() -> str:
        raise ValueError("400 Bad Request")

    try:
        bad_request()
    except ValueError as exc:
        lines.append(f"non-transient error not retried: {exc}")
    return lines
