"""Repository.

Intent: mediate between the domain and data-mapping layers using a collection-like interface
for accessing domain objects.

``CustomerService`` depends on the ``CustomerRepository`` protocol, so the in-memory
implementation used here can be swapped for a SQL or HTTP one without touching the service.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, replace
from typing import Protocol


@dataclass(frozen=True)
class Customer:
    id: int
    name: str
    email: str
    active: bool = True


class CustomerRepository(Protocol):
    def add(self, name: str, email: str) -> Customer: ...
    def get(self, customer_id: int) -> Customer | None: ...
    def find_by_email(self, email: str) -> Customer | None: ...
    def list_active(self) -> list[Customer]: ...
    def save(self, customer: Customer) -> None: ...


class InMemoryCustomerRepository:
    def __init__(self) -> None:
        self._rows: dict[int, Customer] = {}
        self._ids = itertools.count(1)

    def add(self, name: str, email: str) -> Customer:
        customer = Customer(next(self._ids), name, email.lower())
        self._rows[customer.id] = customer
        return customer

    def get(self, customer_id: int) -> Customer | None:
        return self._rows.get(customer_id)

    def find_by_email(self, email: str) -> Customer | None:
        return next((c for c in self._rows.values() if c.email == email.lower()), None)

    def list_active(self) -> list[Customer]:
        return [c for c in self._rows.values() if c.active]

    def save(self, customer: Customer) -> None:
        self._rows[customer.id] = customer


class CustomerService:
    def __init__(self, repo: CustomerRepository) -> None:
        self._repo = repo

    def register(self, name: str, email: str) -> Customer:
        if self._repo.find_by_email(email):
            raise ValueError(f"{email} is already registered")
        return self._repo.add(name, email)

    def deactivate(self, customer_id: int) -> None:
        customer = self._repo.get(customer_id)
        if customer is None:
            raise KeyError(customer_id)
        self._repo.save(replace(customer, active=False))


def demo() -> list[str]:
    service = CustomerService(InMemoryCustomerRepository())
    repo = service._repo
    alice = service.register("Alice", "alice@example.com")
    service.register("Bob", "bob@example.com")
    lines = [f"registered: {[c.name for c in repo.list_active()]}"]
    try:
        service.register("Alice again", "ALICE@example.com")
    except ValueError as exc:
        lines.append(f"rejected: {exc}")
    service.deactivate(alice.id)
    lines.append(f"active after deactivating Alice: {[c.name for c in repo.list_active()]}")
    return lines
