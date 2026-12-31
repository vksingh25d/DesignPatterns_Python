"""Null Object.

Intent: provide an object with neutral, do-nothing behaviour as a stand-in for "no object", so
clients needn't check for ``None`` everywhere.
"""

from __future__ import annotations

from typing import Protocol


class Logger(Protocol):
    def log(self, message: str) -> None: ...


class ListLogger:
    def __init__(self) -> None:
        self.messages: list[str] = []

    def log(self, message: str) -> None:
        self.messages.append(message)


class NullLogger:
    def log(self, message: str) -> None:
        pass


class PaymentService:
    def __init__(self, logger: Logger | None = None) -> None:
        self._logger: Logger = logger or NullLogger()

    def pay(self, amount: int) -> str:
        self._logger.log(f"charging {amount}")  # no 'if self._logger is not None' needed
        return f"charged {amount}"


def demo() -> list[str]:
    logger = ListLogger()
    with_logging = PaymentService(logger).pay(10)
    without_logging = PaymentService().pay(20)
    return [
        f"with ListLogger: {with_logging}, logged={logger.messages}",
        f"with NullLogger: {without_logging}, nothing logged and no None checks",
    ]
