"""Singleton.

Intent: ensure a class has only one instance and provide a global point of access to it.

``SingletonMeta`` is a thread-safe metaclass implementation. In idiomatic Python a module-level
object is often enough; prefer passing dependencies explicitly (see Dependency Injection) and
reach for a Singleton only for truly process-wide resources.
"""

from __future__ import annotations

import threading
from typing import Any, ClassVar


class SingletonMeta(type):
    _instances: ClassVar[dict[type, Any]] = {}
    _lock: ClassVar[threading.Lock] = threading.Lock()

    def __call__(cls, *args: Any, **kwargs: Any) -> Any:
        if cls not in SingletonMeta._instances:
            with SingletonMeta._lock:
                if cls not in SingletonMeta._instances:
                    SingletonMeta._instances[cls] = super().__call__(*args, **kwargs)
        return SingletonMeta._instances[cls]


class AppConfig(metaclass=SingletonMeta):
    def __init__(self) -> None:
        self._settings: dict[str, str] = {"env": "dev"}

    def get(self, key: str) -> str | None:
        return self._settings.get(key)

    def set(self, key: str, value: str) -> None:
        self._settings[key] = value


def demo() -> list[str]:
    a = AppConfig()
    b = AppConfig()
    a.set("env", "prod")
    return [f"same instance: {a is b}", f"env seen through second reference: {b.get('env')}"]
