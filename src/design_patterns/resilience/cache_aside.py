"""Cache-Aside (lazy loading).

Intent: the application checks the cache first, loads from the data store on a miss and puts the
result in the cache (with a TTL); writes go to the store and invalidate the cached entry.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import Generic, TypeVar

K = TypeVar("K")
V = TypeVar("V")


class TtlCache(Generic[K, V]):
    def __init__(self, ttl: float, clock: Callable[[], float] = time.monotonic) -> None:
        self._ttl = ttl
        self._clock = clock
        self._items: dict[K, tuple[float, V]] = {}

    def get(self, key: K) -> V | None:
        entry = self._items.get(key)
        if entry is None:
            return None
        expires, value = entry
        if self._clock() >= expires:
            del self._items[key]
            return None
        return value

    def set(self, key: K, value: V) -> None:
        self._items[key] = (self._clock() + self._ttl, value)

    def invalidate(self, key: K) -> None:
        self._items.pop(key, None)


class ProductStore:
    def __init__(self) -> None:
        self.rows = {"sku-1": "Keyboard, 49.00"}
        self.reads = 0

    def load(self, sku: str) -> str | None:
        self.reads += 1
        return self.rows.get(sku)

    def save(self, sku: str, value: str) -> None:
        self.rows[sku] = value


class ProductService:
    def __init__(self, store: ProductStore, cache: TtlCache[str, str]) -> None:
        self.store = store
        self.cache = cache

    def get(self, sku: str) -> str | None:
        cached = self.cache.get(sku)
        if cached is not None:
            return cached
        value = self.store.load(sku)
        if value is not None:
            self.cache.set(sku, value)
        return value

    def update(self, sku: str, value: str) -> None:
        self.store.save(sku, value)
        self.cache.invalidate(sku)


def demo() -> list[str]:
    now = [0.0]
    service = ProductService(ProductStore(), TtlCache(ttl=60, clock=lambda: now[0]))
    lines = []
    for label in ("first read (miss)", "second read (hit)"):
        lines.append(f"{label}: {service.get('sku-1')} | store reads={service.store.reads}")
    service.update("sku-1", "Keyboard, 39.00")
    lines.append(
        f"after update (invalidated): {service.get('sku-1')} | store reads={service.store.reads}"
    )
    now[0] = 61
    lines.append(f"after TTL expiry: {service.get('sku-1')} | store reads={service.store.reads}")
    return lines
