"""Decorator.

Intent: attach additional responsibilities to an object dynamically; decorators provide a
flexible alternative to subclassing for extending behaviour.

``DataSource`` wrappers add compression and encoding around any source, in any order. (Python's
``@decorator`` syntax applies the same idea to functions.)
"""

from __future__ import annotations

import base64
import zlib
from abc import ABC, abstractmethod


class DataSource(ABC):
    @abstractmethod
    def write(self, data: bytes) -> None: ...

    @abstractmethod
    def read(self) -> bytes: ...


class MemoryDataSource(DataSource):
    def __init__(self) -> None:
        self.stored = b""

    def write(self, data: bytes) -> None:
        self.stored = data

    def read(self) -> bytes:
        return self.stored


class DataSourceDecorator(DataSource):
    def __init__(self, wrapped: DataSource) -> None:
        self._wrapped = wrapped

    def write(self, data: bytes) -> None:
        self._wrapped.write(data)

    def read(self) -> bytes:
        return self._wrapped.read()


class CompressionDecorator(DataSourceDecorator):
    def write(self, data: bytes) -> None:
        super().write(zlib.compress(data))

    def read(self) -> bytes:
        return zlib.decompress(super().read())


class Base64Decorator(DataSourceDecorator):
    def write(self, data: bytes) -> None:
        super().write(base64.b64encode(data))

    def read(self) -> bytes:
        return base64.b64decode(super().read())


def demo() -> list[str]:
    raw = MemoryDataSource()
    source = Base64Decorator(CompressionDecorator(raw))
    payload = b"design patterns " * 8
    source.write(payload)
    return [
        f"payload: {len(payload)} bytes",
        f"stored (compressed, then base64): {len(raw.stored)} bytes",
        f"round-trip ok: {source.read() == payload}",
    ]
