"""Saga (orchestration).

Intent: keep data consistent across services without a distributed transaction. A saga is a
sequence of local transactions; if one fails, compensating transactions undo the steps that
already succeeded, in reverse order.

Here a central ``SagaOrchestrator`` tells each participant what to do and runs compensations.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field


@dataclass(frozen=True)
class SagaStep:
    name: str
    action: Callable[[dict[str, object]], None]
    compensation: Callable[[dict[str, object]], None]


@dataclass
class SagaResult:
    succeeded: bool
    log: list[str] = field(default_factory=list)


class SagaOrchestrator:
    def __init__(self, steps: list[SagaStep]) -> None:
        self._steps = steps

    def execute(self, ctx: dict[str, object]) -> SagaResult:
        result = SagaResult(succeeded=True)
        done: list[SagaStep] = []
        for step in self._steps:
            try:
                step.action(ctx)
            except Exception as exc:
                result.succeeded = False
                result.log.append(f"{step.name} FAILED: {exc}")
                for prev in reversed(done):
                    prev.compensation(ctx)
                    result.log.append(f"compensated {prev.name}")
                return result
            done.append(step)
            result.log.append(f"{step.name} ok")
        return result


class OrderService:
    def __init__(self) -> None:
        self.status: dict[str, str] = {}

    def create(self, ctx: dict[str, object]) -> None:
        self.status[str(ctx["order"])] = "PENDING"

    def reject(self, ctx: dict[str, object]) -> None:
        self.status[str(ctx["order"])] = "REJECTED"

    def approve(self, ctx: dict[str, object]) -> None:
        self.status[str(ctx["order"])] = "APPROVED"


class PaymentService:
    def __init__(self, balance: int) -> None:
        self.balance = balance

    def charge(self, ctx: dict[str, object]) -> None:
        amount = int(str(ctx["amount"]))
        if amount > self.balance:
            raise ValueError("card declined")
        self.balance -= amount

    def refund(self, ctx: dict[str, object]) -> None:
        self.balance += int(str(ctx["amount"]))


class InventoryService:
    def __init__(self, stock: int) -> None:
        self.stock = stock

    def reserve(self, ctx: dict[str, object]) -> None:
        qty = int(str(ctx["qty"]))
        if qty > self.stock:
            raise ValueError("out of stock")
        self.stock -= qty

    def release(self, ctx: dict[str, object]) -> None:
        self.stock += int(str(ctx["qty"]))


def build(
    balance: int, stock: int
) -> tuple[SagaOrchestrator, OrderService, PaymentService, InventoryService]:
    orders, payments, inventory = OrderService(), PaymentService(balance), InventoryService(stock)
    saga = SagaOrchestrator(
        [
            SagaStep("create order", orders.create, orders.reject),
            SagaStep("charge payment", payments.charge, payments.refund),
            SagaStep("reserve stock", inventory.reserve, inventory.release),
            SagaStep("approve order", orders.approve, orders.reject),
        ]
    )
    return saga, orders, payments, inventory


def demo() -> list[str]:
    lines = []
    for label, qty in (("happy path", 2), ("stock failure", 10)):
        saga, orders, payments, inventory = build(balance=100, stock=5)
        result = saga.execute({"order": "o-1", "amount": 40, "qty": qty})
        lines.append(f"{label}: {' -> '.join(result.log)}")
        lines.append(
            f"  order={orders.status['o-1']} balance={payments.balance} stock={inventory.stock}"
        )
    return lines
