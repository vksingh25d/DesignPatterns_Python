"""Idempotent Consumer.

Intent: make processing a message more than once have the same effect as processing it once,
which is required with at-least-once delivery. The consumer records processed message ids
(in the same transaction as its side effects) and skips duplicates.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Message:
    id: str
    account: str
    amount: int


@dataclass
class AccountProjection:
    balances: dict[str, int] = field(default_factory=dict)
    processed: set[str] = field(default_factory=set)

    def handle(self, message: Message) -> bool:
        if message.id in self.processed:
            return False
        self.balances[message.account] = self.balances.get(message.account, 0) + message.amount
        self.processed.add(message.id)
        return True


def demo() -> list[str]:
    consumer = AccountProjection()
    deliveries = [
        Message("m1", "alice", 100),
        Message("m2", "alice", -30),
        Message("m1", "alice", 100),  # redelivered after a lost ack
        Message("m3", "bob", 50),
        Message("m2", "alice", -30),  # redelivered
    ]
    lines = [
        f"{m.id} {m.amount:+d} -> {'applied' if consumer.handle(m) else 'duplicate skipped'}"
        for m in deliveries
    ]
    lines.append(f"balances: {consumer.balances}")
    return lines
