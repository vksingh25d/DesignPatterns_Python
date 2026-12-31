"""Saga (choreography).

Intent: the same consistency goal as an orchestrated saga, but with no coordinator: each service
reacts to domain events published by the others and publishes its own, including the failure
events that trigger compensations upstream.
"""

from __future__ import annotations

from collections import defaultdict, deque
from collections.abc import Callable
from typing import Any

Handler = Callable[[dict[str, Any]], None]


class EventBus:
    """Delivers events asynchronously (queued) so handlers never call each other directly."""

    def __init__(self) -> None:
        self._handlers: dict[str, list[Handler]] = defaultdict(list)
        self._queue: deque[tuple[str, dict[str, Any]]] = deque()
        self.trace: list[str] = []

    def subscribe(self, event: str, handler: Handler) -> None:
        self._handlers[event].append(handler)

    def publish(self, event: str, payload: dict[str, Any]) -> None:
        self._queue.append((event, payload))

    def drain(self) -> None:
        while self._queue:
            event, payload = self._queue.popleft()
            self.trace.append(event)
            for handler in self._handlers[event]:
                handler(payload)


class OrderService:
    def __init__(self, bus: EventBus) -> None:
        self.bus = bus
        self.orders: dict[str, str] = {}
        bus.subscribe("StockReserved", lambda e: self._set(e["order"], "CONFIRMED"))
        bus.subscribe("PaymentFailed", lambda e: self._set(e["order"], "CANCELLED"))

    def place(self, order: str, qty: int, amount: int) -> None:
        self.orders[order] = "PENDING"
        self.bus.publish("OrderCreated", {"order": order, "qty": qty, "amount": amount})

    def _set(self, order: str, status: str) -> None:
        self.orders[order] = status


class PaymentService:
    def __init__(self, bus: EventBus, balance: int) -> None:
        self.bus = bus
        self.balance = balance
        bus.subscribe("OrderCreated", self.on_order_created)
        bus.subscribe("StockFailed", self.on_stock_failed)

    def on_order_created(self, e: dict[str, Any]) -> None:
        if e["amount"] > self.balance:
            self.bus.publish("PaymentFailed", e)
        else:
            self.balance -= e["amount"]
            self.bus.publish("PaymentCompleted", e)

    def on_stock_failed(self, e: dict[str, Any]) -> None:
        self.balance += e["amount"]
        self.bus.publish("PaymentFailed", e)


class InventoryService:
    def __init__(self, bus: EventBus, stock: int) -> None:
        self.bus = bus
        self.stock = stock
        bus.subscribe("PaymentCompleted", self.on_payment_completed)

    def on_payment_completed(self, e: dict[str, Any]) -> None:
        if e["qty"] > self.stock:
            self.bus.publish("StockFailed", e)
        else:
            self.stock -= e["qty"]
            self.bus.publish("StockReserved", e)


def run(
    qty: int, amount: int, balance: int = 100, stock: int = 5
) -> tuple[str, list[str], int, int]:
    bus = EventBus()
    orders = OrderService(bus)
    payments = PaymentService(bus, balance)
    inventory = InventoryService(bus, stock)
    orders.place("o-1", qty, amount)
    bus.drain()
    return orders.orders["o-1"], bus.trace, payments.balance, inventory.stock


def demo() -> list[str]:
    lines = []
    for label, qty, amount in (
        ("happy path", 2, 40),
        ("out of stock", 9, 40),
        ("declined", 1, 500),
    ):
        status, trace, balance, stock = run(qty, amount)
        lines.append(
            f"{label}: {' -> '.join(trace)} => {status} (balance={balance}, stock={stock})"
        )
    return lines
