"""Specification.

Intent: encapsulate a business rule in an object that answers ``is_satisfied_by`` and can be
combined with others using boolean logic (``&``, ``|``, ``~``).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")


class Specification(ABC, Generic[T]):
    @abstractmethod
    def is_satisfied_by(self, candidate: T) -> bool: ...

    def __and__(self, other: Specification[T]) -> Specification[T]:
        return Predicate(lambda c: self.is_satisfied_by(c) and other.is_satisfied_by(c))

    def __or__(self, other: Specification[T]) -> Specification[T]:
        return Predicate(lambda c: self.is_satisfied_by(c) or other.is_satisfied_by(c))

    def __invert__(self) -> Specification[T]:
        return Predicate(lambda c: not self.is_satisfied_by(c))

    def filter(self, items: Iterable[T]) -> list[T]:
        return [item for item in items if self.is_satisfied_by(item)]


class Predicate(Specification[T]):
    def __init__(self, fn: Callable[[T], bool]) -> None:
        self._fn = fn

    def is_satisfied_by(self, candidate: T) -> bool:
        return self._fn(candidate)


@dataclass(frozen=True)
class Product:
    name: str
    category: str
    price: float
    in_stock: bool


class InCategory(Specification[Product]):
    def __init__(self, category: str) -> None:
        self.category = category

    def is_satisfied_by(self, candidate: Product) -> bool:
        return candidate.category == self.category


class PriceBelow(Specification[Product]):
    def __init__(self, limit: float) -> None:
        self.limit = limit

    def is_satisfied_by(self, candidate: Product) -> bool:
        return candidate.price < self.limit


class InStock(Specification[Product]):
    def is_satisfied_by(self, candidate: Product) -> bool:
        return candidate.in_stock


def demo() -> list[str]:
    products = [
        Product("Laptop", "electronics", 999.0, True),
        Product("Headphones", "electronics", 79.0, True),
        Product("Charger", "electronics", 25.0, False),
        Product("Novel", "books", 12.0, True),
    ]
    affordable_electronics = InCategory("electronics") & PriceBelow(100) & InStock()
    books_or_out_of_stock = InCategory("books") | ~InStock()
    cheap = [p.name for p in affordable_electronics.filter(products)]
    books_or_missing = [p.name for p in books_or_out_of_stock.filter(products)]
    return [
        f"affordable electronics in stock: {cheap}",
        f"books or out of stock: {books_or_missing}",
    ]
