"""Object Pool.

Intent: reuse a bounded set of expensive objects (connections, buffers) instead of creating
and destroying them per request.

``Pool.acquire`` is a context manager that returns the object to the pool afterwards, resets
it, and blocks (with a timeout) when every object is in use.
"""

from __future__ import annotations

import itertools
import queue
import threading
from collections.abc import Iterator
from contextlib import contextmanager


class Connection:
    _ids = itertools.count(1)

    def __init__(self) -> None:
        self.id = next(Connection._ids)
        self.queries: list[str] = []

    def execute(self, sql: str) -> str:
        self.queries.append(sql)
        return f"conn-{self.id} ran {sql!r}"

    def reset(self) -> None:
        self.queries.clear()


class PoolExhausted(Exception):
    pass


class Pool:
    def __init__(self, max_size: int) -> None:
        self._idle: queue.LifoQueue[Connection] = queue.LifoQueue()
        self._created = 0
        self._max = max_size
        self._lock = threading.Lock()

    @property
    def created(self) -> int:
        return self._created

    def _get(self, timeout: float) -> Connection:
        try:
            return self._idle.get_nowait()
        except queue.Empty:
            pass
        with self._lock:
            if self._created < self._max:
                self._created += 1
                return Connection()
        try:
            return self._idle.get(timeout=timeout)
        except queue.Empty:
            raise PoolExhausted(f"no connection free within {timeout}s") from None

    @contextmanager
    def acquire(self, timeout: float = 1.0) -> Iterator[Connection]:
        conn = self._get(timeout)
        try:
            yield conn
        finally:
            conn.reset()
            self._idle.put(conn)


def demo() -> list[str]:
    pool = Pool(max_size=2)
    lines = []
    for i in range(4):
        with pool.acquire() as conn:
            lines.append(conn.execute(f"SELECT {i}"))
    with pool.acquire() as a, pool.acquire() as b:
        lines.append(f"two concurrent connections: conn-{a.id}, conn-{b.id}")
        try:
            with pool.acquire(timeout=0.01):
                pass
        except PoolExhausted as exc:
            lines.append(f"third request: {exc}")
    lines.append(f"connections created in total: {pool.created}")
    return lines
