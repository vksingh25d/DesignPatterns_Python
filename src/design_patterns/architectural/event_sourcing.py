"""Event Sourcing.

Intent: persist an entity as the append-only sequence of events that changed it; current state
is derived by replaying them, which also gives a full audit trail and temporal queries.

``EventStore`` enforces optimistic concurrency with ``expected_version``; ``BankAccount`` is
rebuilt from its stream.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Opened:
    owner: str


@dataclass(frozen=True)
class Deposited:
    amount: int


@dataclass(frozen=True)
class Withdrawn:
    amount: int


Event = Opened | Deposited | Withdrawn


class ConcurrencyError(Exception):
    pass


class EventStore:
    def __init__(self) -> None:
        self._streams: dict[str, list[Event]] = {}

    def append(self, stream_id: str, events: list[Event], expected_version: int) -> None:
        stream = self._streams.setdefault(stream_id, [])
        if len(stream) != expected_version:
            raise ConcurrencyError(
                f"{stream_id}: expected version {expected_version}, actual {len(stream)}"
            )
        stream.extend(events)

    def load(self, stream_id: str) -> list[Event]:
        return list(self._streams.get(stream_id, []))


class BankAccount:
    def __init__(self, account_id: str) -> None:
        self.id = account_id
        self.owner = ""
        self.balance = 0
        self.version = 0
        self._pending: list[Event] = []

    # --- rebuilding state ------------------------------------------------------------------
    @classmethod
    def from_history(cls, account_id: str, events: list[Event]) -> BankAccount:
        account = cls(account_id)
        for event in events:
            account._apply(event)
            account.version += 1
        return account

    def _apply(self, event: Event) -> None:
        if isinstance(event, Opened):
            self.owner = event.owner
        elif isinstance(event, Deposited):
            self.balance += event.amount
        else:
            self.balance -= event.amount

    def _raise(self, event: Event) -> None:
        self._apply(event)
        self._pending.append(event)

    # --- commands --------------------------------------------------------------------------
    def open(self, owner: str) -> None:
        self._raise(Opened(owner))

    def deposit(self, amount: int) -> None:
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self._raise(Deposited(amount))

    def withdraw(self, amount: int) -> None:
        if amount > self.balance:
            raise ValueError("insufficient funds")
        self._raise(Withdrawn(amount))

    def save(self, store: EventStore) -> None:
        store.append(self.id, self._pending, expected_version=self.version)
        self.version += len(self._pending)
        self._pending = []


def demo() -> list[str]:
    store = EventStore()
    account = BankAccount("acc-1")
    account.open("alice")
    account.deposit(100)
    account.withdraw(30)
    account.save(store)

    rebuilt = BankAccount.from_history("acc-1", store.load("acc-1"))
    as_of_second_event = BankAccount.from_history("acc-1", store.load("acc-1")[:2])
    lines = [
        f"events: {store.load('acc-1')}",
        f"rebuilt balance: {rebuilt.balance} (version {rebuilt.version})",
        f"balance as of event 2: {as_of_second_event.balance}",
    ]
    stale = BankAccount.from_history("acc-1", store.load("acc-1")[:2])
    stale.deposit(5)
    try:
        stale.save(store)
    except ConcurrencyError as exc:
        lines.append(f"stale writer rejected: {exc}")
    return lines
