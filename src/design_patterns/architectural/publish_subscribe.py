"""Publish-Subscribe.

Intent: let publishers emit messages to named topics without knowing the subscribers; a broker
delivers each message to every subscriber of matching topics.

``MessageBroker`` supports wildcard subscriptions (``orders.*``) and isolates a failing
subscriber so the others still get the message (failures go to a dead-letter list).
"""

from __future__ import annotations

import fnmatch
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

Subscriber = Callable[[str, dict[str, Any]], None]


@dataclass
class MessageBroker:
    _subscriptions: list[tuple[str, Subscriber]] = field(default_factory=list)
    dead_letters: list[tuple[str, str]] = field(default_factory=list)

    def subscribe(self, pattern: str, subscriber: Subscriber) -> None:
        self._subscriptions.append((pattern, subscriber))

    def publish(self, topic: str, message: dict[str, Any]) -> int:
        delivered = 0
        for pattern, subscriber in self._subscriptions:
            if fnmatch.fnmatchcase(topic, pattern):
                try:
                    subscriber(topic, message)
                    delivered += 1
                except Exception as exc:
                    self.dead_letters.append((topic, f"{type(exc).__name__}: {exc}"))
        return delivered


def demo() -> list[str]:
    broker = MessageBroker()
    log: list[str] = []
    broker.subscribe("orders.created", lambda t, m: log.append(f"billing invoices order {m['id']}"))
    broker.subscribe("orders.*", lambda t, m: log.append(f"audit saw {t} for {m['id']}"))
    broker.subscribe("users.*", lambda t, m: log.append(f"crm syncs user {m['id']}"))

    def flaky(topic: str, message: dict[str, Any]) -> None:
        raise RuntimeError("email server down")

    broker.subscribe("orders.shipped", flaky)
    broker.publish("orders.created", {"id": 1})
    broker.publish("orders.shipped", {"id": 1})
    broker.publish("users.signed_up", {"id": 7})
    return [*log, f"dead letters: {broker.dead_letters}"]
