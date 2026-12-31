"""Chain of Responsibility.

Intent: avoid coupling the sender of a request to its receiver by giving more than one object a
chance to handle it; chain the receivers and pass the request along until one handles it.

Support tickets escalate from a FAQ bot to first-line support, engineering and a manager.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class Ticket:
    subject: str
    severity: int  # 1 (trivial) .. 4 (critical)


class Handler(ABC):
    def __init__(self) -> None:
        self._next: Handler | None = None

    def set_next(self, handler: Handler) -> Handler:
        self._next = handler
        return handler

    def handle(self, ticket: Ticket) -> str:
        if self.can_handle(ticket):
            return f"{type(self).__name__} handled '{ticket.subject}'"
        if self._next is None:
            return f"nobody handled '{ticket.subject}'"
        return self._next.handle(ticket)

    @abstractmethod
    def can_handle(self, ticket: Ticket) -> bool: ...


class FaqBot(Handler):
    def can_handle(self, ticket: Ticket) -> bool:
        return ticket.severity == 1 and "password" in ticket.subject.lower()


class FirstLineSupport(Handler):
    def can_handle(self, ticket: Ticket) -> bool:
        return ticket.severity <= 2


class Engineering(Handler):
    def can_handle(self, ticket: Ticket) -> bool:
        return ticket.severity == 3


class Manager(Handler):
    def can_handle(self, ticket: Ticket) -> bool:
        return ticket.severity == 4


def build_chain() -> Handler:
    head = FaqBot()
    head.set_next(FirstLineSupport()).set_next(Engineering()).set_next(Manager())
    return head


def demo() -> list[str]:
    chain = build_chain()
    tickets = [
        Ticket("Reset password", 1),
        Ticket("Invoice missing", 2),
        Ticket("API returns 500", 3),
        Ticket("Data breach suspected", 4),
        Ticket("Unknown", 9),
    ]
    return [chain.handle(t) for t in tickets]
