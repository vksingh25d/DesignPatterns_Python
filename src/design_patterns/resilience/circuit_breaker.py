"""Circuit Breaker.

Intent: stop calling a dependency that keeps failing, fail fast while it recovers, then probe it
with a trial call before resuming normal traffic.

States: CLOSED (calls pass; failures counted) -> OPEN after ``failure_threshold`` consecutive
failures (calls rejected) -> HALF_OPEN after ``recovery_timeout`` (one trial call) -> CLOSED on
success or OPEN again on failure. The clock is injectable for tests.
"""

from __future__ import annotations

import enum
import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


class State(enum.Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class CircuitOpenError(Exception):
    pass


class CircuitBreaker:
    def __init__(
        self,
        failure_threshold: int = 3,
        recovery_timeout: float = 30.0,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self._clock = clock
        self._state = State.CLOSED
        self._failures = 0
        self._opened_at = 0.0

    @property
    def state(self) -> State:
        if self._state is State.OPEN and self._clock() - self._opened_at >= self.recovery_timeout:
            self._state = State.HALF_OPEN
        return self._state

    def call(self, fn: Callable[[], T]) -> T:
        if self.state is State.OPEN:
            raise CircuitOpenError("circuit is open; failing fast")
        try:
            result = fn()
        except Exception:
            self._on_failure()
            raise
        self._on_success()
        return result

    def _on_success(self) -> None:
        self._failures = 0
        self._state = State.CLOSED

    def _on_failure(self) -> None:
        self._failures += 1
        if self._state is State.HALF_OPEN or self._failures >= self.failure_threshold:
            self._state = State.OPEN
            self._opened_at = self._clock()


def demo() -> list[str]:
    now = [0.0]
    breaker = CircuitBreaker(failure_threshold=2, recovery_timeout=10, clock=lambda: now[0])
    healthy = [False]

    def inventory_service() -> str:
        if not healthy[0]:
            raise ConnectionError("inventory service unavailable")
        return "stock=42"

    lines = []

    def attempt(label: str) -> None:
        try:
            lines.append(f"{label}: {breaker.call(inventory_service)} [{breaker.state.value}]")
        except Exception as exc:
            lines.append(f"{label}: {type(exc).__name__} [{breaker.state.value}]")

    attempt("t=0 call 1")
    attempt("t=0 call 2")
    attempt("t=0 call 3")
    now[0] = 11
    healthy[0] = True
    attempt("t=11 trial")
    attempt("t=11 call")
    return lines
