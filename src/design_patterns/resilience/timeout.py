"""Timeout and Fallback.

Intent: never wait on a dependency longer than a deadline; when it doesn't answer in time (or
fails), return a degraded fallback instead of blocking the caller.
"""

from __future__ import annotations

import concurrent.futures as cf
import threading
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")

_executor = cf.ThreadPoolExecutor(max_workers=4, thread_name_prefix="timeout")


def call_with_timeout(fn: Callable[[], T], timeout: float) -> T:
    future = _executor.submit(fn)
    try:
        return future.result(timeout=timeout)
    except cf.TimeoutError:
        future.cancel()
        raise TimeoutError(f"call did not finish within {timeout}s") from None


def with_fallback(fn: Callable[[], T], timeout: float, fallback: Callable[[Exception], T]) -> T:
    try:
        return call_with_timeout(fn, timeout)
    except Exception as exc:
        return fallback(exc)


def demo() -> list[str]:
    unblock = threading.Event()

    def fast_recommendations() -> list[str]:
        return ["book", "lamp"]

    def slow_recommendations() -> list[str]:
        unblock.wait(timeout=1)
        return ["personalised"]

    def popular_items(exc: Exception) -> list[str]:
        return ["bestseller-1", "bestseller-2"]

    lines = [f"fast service: {with_fallback(fast_recommendations, 0.5, popular_items)}"]
    lines.append(f"slow service: {with_fallback(slow_recommendations, 0.05, popular_items)}")
    unblock.set()
    return lines
