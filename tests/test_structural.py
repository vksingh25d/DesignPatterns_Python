from __future__ import annotations

from decimal import Decimal

import pytest

from design_patterns.structural.adapter import LegacyPaymentAdapter, LegacyPaymentGateway, checkout
from design_patterns.structural.bridge import (
    AlertNotification,
    EmailChannel,
    ReminderNotification,
    SmsChannel,
)
from design_patterns.structural.composite import Directory, File
from design_patterns.structural.decorator import (
    Base64Decorator,
    CompressionDecorator,
    MemoryDataSource,
)
from design_patterns.structural.facade import Inventory, OrderFacade, Payments, Shipping
from design_patterns.structural.flyweight import Forest, TreeTypeFactory
from design_patterns.structural.proxy import WeatherProxy


def test_adapter_lets_legacy_gateway_satisfy_new_interface() -> None:
    adapter = LegacyPaymentAdapter(LegacyPaymentGateway())
    assert adapter.pay(Decimal("12.34"), "USD") is True
    assert checkout(adapter, Decimal("5"))


def test_bridge_combines_abstractions_and_implementations() -> None:
    results = {
        kind(channel).notify("bob", "hi")
        for kind in (AlertNotification, ReminderNotification)
        for channel in (EmailChannel(), SmsChannel())
    }
    assert len(results) == 4


def test_composite_treats_leaves_and_branches_uniformly() -> None:
    root = Directory("root", File("a", 10), Directory("sub", File("b", 5), File("c", 7)))
    assert root.size() == 22
    assert len(root.render()) == 5


def test_decorators_stack_and_round_trip() -> None:
    raw = MemoryDataSource()
    source = Base64Decorator(CompressionDecorator(raw))
    payload = b"hello " * 50
    source.write(payload)
    assert source.read() == payload
    assert raw.read() != payload


def test_facade_hides_subsystem_coordination() -> None:
    inventory = Inventory({"sku": 2})
    facade = OrderFacade(inventory, Payments(), Shipping())
    assert facade.place_order("alice", "sku", 1, 10).startswith("confirmed")
    assert facade.place_order("alice", "sku", 1, 9999) == "rejected: payment declined"
    assert inventory.stock["sku"] == 1
    assert facade.place_order("alice", "sku", 5, 1) == "rejected: out of stock"


def test_flyweight_shares_intrinsic_state() -> None:
    factory = TreeTypeFactory()
    forest = Forest(factory)
    for i in range(100):
        forest.plant(i, i, "oak", "green", "rough")
    assert len(forest.trees) == 100
    assert len(factory) == 1
    assert forest.trees[0].kind is forest.trees[99].kind


def test_proxy_is_lazy_caches_and_controls_access() -> None:
    proxy = WeatherProxy({"London"})
    assert proxy._real is None
    proxy.forecast("London")
    proxy.forecast("London")
    assert proxy.real.calls == 1
    with pytest.raises(PermissionError):
        proxy.forecast("Paris")
