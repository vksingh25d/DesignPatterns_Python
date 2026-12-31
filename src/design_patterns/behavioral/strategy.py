"""Strategy.

Intent: define a family of algorithms, encapsulate each one, and make them interchangeable;
the algorithm varies independently from the clients that use it.

``Checkout`` delegates pricing to a ``PricingStrategy``; strategies are swapped at runtime.
Plain functions satisfy the protocol too.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Protocol


class PricingStrategy(Protocol):
    def __call__(self, subtotal: Decimal) -> Decimal: ...


def regular_price(subtotal: Decimal) -> Decimal:
    return subtotal


class PercentageDiscount:
    def __init__(self, percent: int) -> None:
        self.percent = percent

    def __call__(self, subtotal: Decimal) -> Decimal:
        return (subtotal * (100 - self.percent) / 100).quantize(Decimal("0.01"))


class BulkDiscount:
    def __init__(self, threshold: Decimal, off: Decimal) -> None:
        self.threshold = threshold
        self.off = off

    def __call__(self, subtotal: Decimal) -> Decimal:
        return subtotal - self.off if subtotal >= self.threshold else subtotal


class Checkout:
    def __init__(self, strategy: PricingStrategy = regular_price) -> None:
        self.strategy = strategy

    def total(self, prices: list[Decimal]) -> Decimal:
        return self.strategy(sum(prices, Decimal("0")))


def demo() -> list[str]:
    cart = [Decimal("40.00"), Decimal("25.50"), Decimal("34.50")]
    checkout = Checkout()
    lines = [f"regular:          {checkout.total(cart)}"]
    checkout.strategy = PercentageDiscount(15)
    lines.append(f"15% off:          {checkout.total(cart)}")
    checkout.strategy = BulkDiscount(Decimal("100"), Decimal("12"))
    lines.append(f"12 off over 100:  {checkout.total(cart)}")
    return lines
