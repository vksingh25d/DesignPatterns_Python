"""Adapter.

Intent: convert the interface of a class into another interface clients expect, letting
classes work together that otherwise couldn't because of incompatible interfaces.

A legacy gateway that takes integer cents and returns status codes is adapted to the
``PaymentProcessor`` protocol the checkout uses.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Protocol


class PaymentProcessor(Protocol):
    def pay(self, amount: Decimal, currency: str) -> bool: ...


class LegacyPaymentGateway:
    """Third-party code we cannot change."""

    def __init__(self) -> None:
        self.ledger: list[tuple[int, str]] = []

    def make_payment(self, amount_in_cents: int, currency_code: str) -> int:
        self.ledger.append((amount_in_cents, currency_code))
        return 0 if amount_in_cents > 0 else 99


class LegacyPaymentAdapter:
    def __init__(self, gateway: LegacyPaymentGateway) -> None:
        self._gateway = gateway

    def pay(self, amount: Decimal, currency: str) -> bool:
        cents = int((amount * 100).to_integral_value())
        return self._gateway.make_payment(cents, currency.upper()) == 0


def checkout(processor: PaymentProcessor, total: Decimal) -> str:
    return "paid" if processor.pay(total, "gbp") else "declined"


def demo() -> list[str]:
    gateway = LegacyPaymentGateway()
    adapter = LegacyPaymentAdapter(gateway)
    return [
        f"checkout 19.99 -> {checkout(adapter, Decimal('19.99'))}",
        f"checkout 0.00 -> {checkout(adapter, Decimal('0.00'))}",
        f"legacy ledger saw: {gateway.ledger}",
    ]
