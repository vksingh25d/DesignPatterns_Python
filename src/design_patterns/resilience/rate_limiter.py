"""Rate Limiter (token bucket).

Intent: cap how fast clients may call a service. The bucket holds up to ``capacity`` tokens and
refills at ``rate`` tokens per second; each request spends one token or is rejected, which
allows short bursts while enforcing the average rate. One bucket per client key.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Callable


class TokenBucket:
    def __init__(
        self, capacity: int, rate: float, clock: Callable[[], float] = time.monotonic
    ) -> None:
        self.capacity = capacity
        self.rate = rate
        self._clock = clock
        self._tokens = float(capacity)
        self._last = clock()
        self._lock = threading.Lock()

    def allow(self, cost: float = 1.0) -> bool:
        with self._lock:
            now = self._clock()
            self._tokens = min(self.capacity, self._tokens + (now - self._last) * self.rate)
            self._last = now
            if self._tokens >= cost:
                self._tokens -= cost
                return True
            return False


class RateLimiter:
    def __init__(
        self, capacity: int, rate: float, clock: Callable[[], float] = time.monotonic
    ) -> None:
        self._capacity = capacity
        self._rate = rate
        self._clock = clock
        self._buckets: dict[str, TokenBucket] = {}

    def allow(self, client: str) -> bool:
        if client not in self._buckets:
            self._buckets[client] = TokenBucket(self._capacity, self._rate, self._clock)
        return self._buckets[client].allow()


def demo() -> list[str]:
    now = [0.0]
    limiter = RateLimiter(capacity=3, rate=1.0, clock=lambda: now[0])
    burst = [limiter.allow("alice") for _ in range(5)]
    other = limiter.allow("bob")
    now[0] = 2.0
    after_refill = [limiter.allow("alice") for _ in range(3)]
    return [
        f"alice burst of 5 at t=0: {burst}",
        f"bob has his own bucket: {other}",
        f"alice 3 more at t=2 (2 tokens refilled): {after_refill}",
    ]
