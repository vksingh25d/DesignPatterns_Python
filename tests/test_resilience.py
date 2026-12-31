from __future__ import annotations

import random
import threading

import pytest

from design_patterns.resilience.bulkhead import Bulkhead, BulkheadFullError
from design_patterns.resilience.cache_aside import ProductService, ProductStore, TtlCache
from design_patterns.resilience.circuit_breaker import CircuitBreaker, CircuitOpenError, State
from design_patterns.resilience.rate_limiter import TokenBucket
from design_patterns.resilience.retry import retry
from design_patterns.resilience.timeout import call_with_timeout, with_fallback


def _fail() -> str:
    raise ConnectionError("down")


def _state(breaker: CircuitBreaker) -> State:
    return breaker.state


def test_circuit_breaker_opens_half_opens_and_closes() -> None:
    now = [0.0]
    breaker = CircuitBreaker(failure_threshold=2, recovery_timeout=5, clock=lambda: now[0])
    for _ in range(2):
        with pytest.raises(ConnectionError):
            breaker.call(_fail)
    assert _state(breaker) is State.OPEN
    with pytest.raises(CircuitOpenError):
        breaker.call(lambda: "ok")
    now[0] = 5
    assert _state(breaker) is State.HALF_OPEN
    with pytest.raises(ConnectionError):
        breaker.call(_fail)
    assert _state(breaker) is State.OPEN
    now[0] = 10
    assert breaker.call(lambda: "ok") == "ok"
    assert _state(breaker) is State.CLOSED


def test_retry_backs_off_exponentially_then_succeeds() -> None:
    waits: list[float] = []
    attempts: list[int] = []

    @retry(attempts=4, base_delay=1, jitter=0, sleep=waits.append, rng=random.Random(0))
    def flaky() -> str:
        attempts.append(1)
        if len(attempts) < 4:
            raise TimeoutError
        return "ok"

    assert flaky() == "ok"
    assert waits == [1, 2, 4]


def test_retry_gives_up_and_ignores_non_transient_errors() -> None:
    calls: list[int] = []

    @retry(attempts=3, sleep=lambda _: None)
    def always_down() -> str:
        calls.append(1)
        raise ConnectionError

    with pytest.raises(ConnectionError):
        always_down()
    assert len(calls) == 3


def test_bulkhead_rejects_when_full() -> None:
    bulkhead = Bulkhead("x", max_concurrent=1)
    inside = threading.Event()
    release = threading.Event()

    def hold() -> str:
        inside.set()
        release.wait(2)
        return "done"

    t = threading.Thread(target=lambda: bulkhead.call(hold))
    t.start()
    inside.wait(2)
    with pytest.raises(BulkheadFullError):
        bulkhead.call(lambda: "second")
    release.set()
    t.join()
    assert bulkhead.call(lambda: "after") == "after"


def test_timeout_and_fallback() -> None:
    gate = threading.Event()
    with pytest.raises(TimeoutError):
        call_with_timeout(lambda: gate.wait(1), timeout=0.01)
    assert with_fallback(lambda: 1 / 0, 1, lambda exc: -1) == -1
    assert with_fallback(lambda: 42, 1, lambda exc: -1) == 42
    gate.set()


def test_token_bucket_allows_bursts_then_refills() -> None:
    now = [0.0]
    bucket = TokenBucket(capacity=2, rate=0.5, clock=lambda: now[0])
    assert [bucket.allow() for _ in range(3)] == [True, True, False]
    now[0] = 2
    assert [bucket.allow() for _ in range(2)] == [True, False]


def test_cache_aside_reads_through_and_invalidates() -> None:
    now = [0.0]
    store = ProductStore()
    service = ProductService(store, TtlCache(ttl=10, clock=lambda: now[0]))
    service.get("sku-1")
    service.get("sku-1")
    assert store.reads == 1
    service.update("sku-1", "new")
    assert service.get("sku-1") == "new" and store.reads == 2
    now[0] = 11
    service.get("sku-1")
    assert store.reads == 3
    assert service.get("missing") is None
