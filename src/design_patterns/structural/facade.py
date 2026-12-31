"""Facade.

Intent: provide a unified interface to a set of interfaces in a subsystem, making the subsystem
easier to use.

``OrderFacade.place_order`` hides inventory, payment and shipping behind one call.
"""

from __future__ import annotations


class Inventory:
    def __init__(self, stock: dict[str, int]) -> None:
        self.stock = stock

    def reserve(self, sku: str, qty: int) -> bool:
        if self.stock.get(sku, 0) < qty:
            return False
        self.stock[sku] -= qty
        return True

    def release(self, sku: str, qty: int) -> None:
        self.stock[sku] = self.stock.get(sku, 0) + qty


class Payments:
    def charge(self, customer: str, amount: float) -> bool:
        return amount <= 500


class Shipping:
    def schedule(self, customer: str, sku: str) -> str:
        return f"SHIP-{customer[:3].upper()}-{sku}"


class OrderFacade:
    def __init__(self, inventory: Inventory, payments: Payments, shipping: Shipping) -> None:
        self._inventory = inventory
        self._payments = payments
        self._shipping = shipping

    def place_order(self, customer: str, sku: str, qty: int, unit_price: float) -> str:
        if not self._inventory.reserve(sku, qty):
            return "rejected: out of stock"
        if not self._payments.charge(customer, qty * unit_price):
            self._inventory.release(sku, qty)
            return "rejected: payment declined"
        return f"confirmed: tracking {self._shipping.schedule(customer, sku)}"


def demo() -> list[str]:
    facade = OrderFacade(Inventory({"BOOK": 3}), Payments(), Shipping())
    return [
        facade.place_order("alice", "BOOK", 2, 20.0),
        facade.place_order("bob", "BOOK", 5, 20.0),
        facade.place_order("carol", "BOOK", 1, 900.0),
    ]
