"""CQRS (Command Query Responsibility Segregation).

Intent: use separate models to update information (commands) and to read it (queries).

Commands go through a ``CommandBus`` to handlers that validate against the write model and
emit events; a projection keeps a denormalised read model that a ``QueryBus`` serves.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any


# --- commands, events, queries ------------------------------------------------------------
@dataclass(frozen=True)
class CreateProduct:
    sku: str
    name: str
    price: float


@dataclass(frozen=True)
class ChangePrice:
    sku: str
    new_price: float


@dataclass(frozen=True)
class ProductCreated:
    sku: str
    name: str
    price: float


@dataclass(frozen=True)
class PriceChanged:
    sku: str
    old_price: float
    new_price: float


@dataclass(frozen=True)
class GetCatalog:
    max_price: float | None = None


@dataclass(frozen=True)
class GetPriceHistory:
    sku: str


Event = ProductCreated | PriceChanged


# --- write side ---------------------------------------------------------------------------
class WriteModel:
    def __init__(self, publish: Callable[[Event], None]) -> None:
        self._prices: dict[str, float] = {}
        self._publish = publish

    def handle_create(self, cmd: CreateProduct) -> None:
        if cmd.sku in self._prices:
            raise ValueError(f"{cmd.sku} already exists")
        if cmd.price <= 0:
            raise ValueError("price must be positive")
        self._prices[cmd.sku] = cmd.price
        self._publish(ProductCreated(cmd.sku, cmd.name, cmd.price))

    def handle_change_price(self, cmd: ChangePrice) -> None:
        if cmd.sku not in self._prices:
            raise KeyError(cmd.sku)
        old = self._prices[cmd.sku]
        self._prices[cmd.sku] = cmd.new_price
        self._publish(PriceChanged(cmd.sku, old, cmd.new_price))


class CommandBus:
    def __init__(self) -> None:
        self._handlers: dict[type[Any], Callable[[Any], None]] = {}

    def register(self, command_type: type[Any], handler: Callable[[Any], None]) -> None:
        self._handlers[command_type] = handler

    def dispatch(self, command: object) -> None:
        self._handlers[type(command)](command)


# --- read side ----------------------------------------------------------------------------
class ReadModel:
    """Denormalised views optimised for the queries the UI needs."""

    def __init__(self) -> None:
        self.catalog: dict[str, dict[str, Any]] = {}
        self.price_history: dict[str, list[float]] = {}

    def project(self, event: Event) -> None:
        if isinstance(event, ProductCreated):
            self.catalog[event.sku] = {"name": event.name, "price": event.price}
            self.price_history[event.sku] = [event.price]
        else:
            self.catalog[event.sku]["price"] = event.new_price
            self.price_history[event.sku].append(event.new_price)


class QueryBus:
    def __init__(self, read_model: ReadModel) -> None:
        self._rm = read_model

    def ask(self, query: GetCatalog | GetPriceHistory) -> Any:
        if isinstance(query, GetCatalog):
            return sorted(
                (sku, row["name"], row["price"])
                for sku, row in self._rm.catalog.items()
                if query.max_price is None or row["price"] <= query.max_price
            )
        return list(self._rm.price_history.get(query.sku, []))


def build() -> tuple[CommandBus, QueryBus]:
    read_model = ReadModel()
    write_model = WriteModel(publish=read_model.project)
    commands = CommandBus()
    commands.register(CreateProduct, write_model.handle_create)
    commands.register(ChangePrice, write_model.handle_change_price)
    return commands, QueryBus(read_model)


def demo() -> list[str]:
    commands, queries = build()
    commands.dispatch(CreateProduct("P1", "Keyboard", 49.0))
    commands.dispatch(CreateProduct("P2", "Monitor", 199.0))
    commands.dispatch(ChangePrice("P2", 179.0))
    lines = [
        f"catalog <= 100: {queries.ask(GetCatalog(max_price=100))}",
        f"full catalog:   {queries.ask(GetCatalog())}",
        f"P2 history:     {queries.ask(GetPriceHistory('P2'))}",
    ]
    try:
        commands.dispatch(CreateProduct("P3", "Broken", -1))
    except ValueError as exc:
        lines.append(f"command rejected by write model: {exc}")
    return lines
