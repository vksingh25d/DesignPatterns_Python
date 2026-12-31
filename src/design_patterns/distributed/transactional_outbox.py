"""Transactional Outbox.

Intent: update the database and publish an event reliably without a distributed transaction.
The event is written to an ``outbox`` table in the same local transaction as the business data;
a separate relay polls the outbox and publishes, marking rows sent only after the broker acks.
Delivery is at-least-once, so consumers must be idempotent.
"""

from __future__ import annotations

import itertools
import json
from dataclasses import dataclass, field


@dataclass
class OutboxRow:
    id: int
    topic: str
    payload: str
    sent: bool = False


@dataclass
class Database:
    orders: dict[str, str] = field(default_factory=dict)
    outbox: list[OutboxRow] = field(default_factory=list)
    _ids: itertools.count[int] = field(default_factory=lambda: itertools.count(1))

    def transaction(self, orders: dict[str, str], events: list[tuple[str, dict[str, str]]]) -> None:
        """Both writes succeed or neither does (simulated atomic commit)."""
        new_rows = [OutboxRow(next(self._ids), t, json.dumps(p)) for t, p in events]
        self.orders.update(orders)
        self.outbox.extend(new_rows)


class FlakyBroker:
    def __init__(self, fail_times: int) -> None:
        self.fail_times = fail_times
        self.published: list[str] = []

    def publish(self, topic: str, payload: str) -> None:
        if self.fail_times > 0:
            self.fail_times -= 1
            raise ConnectionError("broker unavailable")
        self.published.append(f"{topic}:{payload}")


class OutboxRelay:
    def __init__(self, db: Database, broker: FlakyBroker) -> None:
        self.db = db
        self.broker = broker

    def poll(self) -> int:
        sent = 0
        for row in (r for r in self.db.outbox if not r.sent):
            try:
                self.broker.publish(row.topic, row.payload)
            except ConnectionError:
                break  # keep ordering; retry on the next poll
            row.sent = True
            sent += 1
        return sent


def place_order(db: Database, order_id: str) -> None:
    db.transaction({order_id: "PLACED"}, [("orders.placed", {"order": order_id})])


def demo() -> list[str]:
    db = Database()
    broker = FlakyBroker(fail_times=1)
    relay = OutboxRelay(db, broker)
    place_order(db, "o-1")
    place_order(db, "o-2")
    lines = [f"orders={db.orders}, outbox pending={sum(not r.sent for r in db.outbox)}"]
    lines.append(f"poll 1 (broker down): sent {relay.poll()}")
    lines.append(f"poll 2 (broker back): sent {relay.poll()}")
    lines.append(f"published: {broker.published}")
    return lines
