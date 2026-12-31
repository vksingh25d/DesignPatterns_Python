from __future__ import annotations

from design_patterns.distributed import saga_choreography, saga_orchestration
from design_patterns.distributed.anti_corruption_layer import CustomerGateway, LegacyCrm
from design_patterns.distributed.api_gateway import ApiGateway, Request, order_service, user_service
from design_patterns.distributed.idempotent_consumer import AccountProjection, Message
from design_patterns.distributed.producer_consumer import run_pipeline
from design_patterns.distributed.service_discovery import DiscoveryClient, ServiceRegistry
from design_patterns.distributed.strangler_fig import (
    StranglerFacade,
    legacy_monolith,
    new_invoicing,
)
from design_patterns.distributed.transactional_outbox import (
    Database,
    FlakyBroker,
    OutboxRelay,
    place_order,
)


def test_orchestrated_saga_compensates_in_reverse_order() -> None:
    saga, orders, payments, inventory = saga_orchestration.build(balance=100, stock=1)
    result = saga.execute({"order": "o", "amount": 30, "qty": 2})
    assert not result.succeeded
    assert result.log[-2:] == ["compensated charge payment", "compensated create order"]
    assert (orders.status["o"], payments.balance, inventory.stock) == ("REJECTED", 100, 1)


def test_orchestrated_saga_happy_path() -> None:
    saga, orders, payments, inventory = saga_orchestration.build(balance=100, stock=5)
    assert saga.execute({"order": "o", "amount": 30, "qty": 2}).succeeded
    assert (orders.status["o"], payments.balance, inventory.stock) == ("APPROVED", 70, 3)


def test_choreographed_saga_reacts_to_events() -> None:
    status, trace, balance, stock = saga_choreography.run(qty=9, amount=40)
    assert status == "CANCELLED"
    assert trace == ["OrderCreated", "PaymentCompleted", "StockFailed", "PaymentFailed"]
    assert (balance, stock) == (100, 5)
    assert saga_choreography.run(qty=1, amount=10)[0] == "CONFIRMED"


def test_outbox_relay_publishes_after_broker_recovers() -> None:
    db = Database()
    broker = FlakyBroker(fail_times=1)
    relay = OutboxRelay(db, broker)
    place_order(db, "o-1")
    assert db.orders == {"o-1": "PLACED"} and len(db.outbox) == 1
    assert relay.poll() == 0
    assert relay.poll() == 1
    assert relay.poll() == 0
    assert len(broker.published) == 1


def test_idempotent_consumer_ignores_redeliveries() -> None:
    consumer = AccountProjection()
    message = Message("m1", "alice", 10)
    assert consumer.handle(message) is True
    assert consumer.handle(message) is False
    assert consumer.balances == {"alice": 10}


def test_api_gateway_auth_routing_aggregation_and_limits() -> None:
    gateway = ApiGateway(
        routes={"/users": user_service, "/orders": order_service},
        valid_tokens={"t"},
        calls_per_token=2,
    )
    assert gateway.handle(Request("/users/1")).status == 401
    assert gateway.handle(Request("/dashboard/1", "t")).body == {"user": "Alice", "order_count": 2}
    assert gateway.handle(Request("/unknown", "t")).status == 404
    assert gateway.handle(Request("/users/1", "t")).status == 429


def test_strangler_routes_migrated_features() -> None:
    facade = StranglerFacade(legacy=legacy_monolith)
    assert facade.handle("invoicing", "a").startswith("legacy")
    facade.migrate("invoicing", new_invoicing)
    assert facade.handle("invoicing", "a").startswith("new")
    facade.migrate("invoicing", new_invoicing, rollout_percent=0)
    assert facade.handle("invoicing", "a").startswith("legacy")


def test_anti_corruption_layer_translates_legacy_model() -> None:
    customer = CustomerGateway(LegacyCrm()).get("42")
    assert customer.id == "42"
    assert customer.full_name == "Alice Smith"
    assert customer.active
    assert str(customer.credit_limit) == "2500"
    assert customer.birth_date.isoformat() == "1990-02-15"


def test_service_discovery_skips_stale_instances() -> None:
    now = [0.0]
    registry = ServiceRegistry(ttl=10, clock=lambda: now[0])
    client = DiscoveryClient(registry)
    registry.register("svc", "a")
    registry.register("svc", "b")
    assert {client.resolve("svc") for _ in range(2)} == {"a", "b"}
    now[0] = 8
    registry.heartbeat("svc", "b")
    now[0] = 12
    assert registry.healthy("svc") == ["b"]


def test_producer_consumer_processes_every_job_once() -> None:
    results, per_worker = run_pipeline(list(range(50)), consumers=4, capacity=2)
    assert results == sorted(i * i for i in range(50))
    assert sum(per_worker.values()) == 50
