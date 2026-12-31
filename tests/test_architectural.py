from __future__ import annotations

import pytest

from design_patterns.architectural import cqrs
from design_patterns.architectural.dependency_injection import (
    Clock,
    Container,
    FakeNotifier,
    FixedClock,
    Notifier,
    ReminderService,
)
from design_patterns.architectural.event_sourcing import BankAccount, ConcurrencyError, EventStore
from design_patterns.architectural.mvc import TaskController, TaskModel, TextView
from design_patterns.architectural.null_object import ListLogger, PaymentService
from design_patterns.architectural.object_pool import Pool, PoolExhausted
from design_patterns.architectural.publish_subscribe import MessageBroker
from design_patterns.architectural.repository import CustomerService, InMemoryCustomerRepository
from design_patterns.architectural.specification import InCategory, InStock, PriceBelow, Product
from design_patterns.architectural.unit_of_work import Database, UnitOfWork, transfer


def test_repository_hides_storage_behind_collection_interface() -> None:
    repo = InMemoryCustomerRepository()
    service = CustomerService(repo)
    alice = service.register("Alice", "Alice@Example.com")
    assert repo.find_by_email("alice@example.com") == alice
    with pytest.raises(ValueError):
        service.register("Other", "alice@example.com")
    service.deactivate(alice.id)
    assert repo.list_active() == []


def test_unit_of_work_commits_atomically_or_not_at_all() -> None:
    db = Database()
    with UnitOfWork(db) as uow:
        uow.register_new("accounts", "A", {"balance": 10})
        uow.register_new("accounts", "B", {"balance": 0})
    with pytest.raises(ValueError):
        transfer(db, "A", "B", 50)
    assert db.tables["accounts"] == {"A": {"balance": 10}, "B": {"balance": 0}}
    assert "ledger" not in db.tables
    assert db.commits == 1


def test_specifications_compose() -> None:
    items = [
        Product("a", "x", 5, True),
        Product("b", "x", 50, True),
        Product("c", "y", 5, False),
    ]
    assert [p.name for p in (InCategory("x") & PriceBelow(10)).filter(items)] == ["a"]
    assert [p.name for p in (InCategory("y") | PriceBelow(10)).filter(items)] == ["a", "c"]
    assert [p.name for p in (~InStock()).filter(items)] == ["c"]


def test_container_injects_dependencies_by_type() -> None:
    container = Container()
    container.register(Clock, FixedClock, singleton=True)  # type: ignore[type-abstract]
    fake = FakeNotifier()
    container.register_instance(Notifier, fake)  # type: ignore[type-abstract]
    service = container.resolve(ReminderService)
    service.remind("bob")
    assert fake.sent == ["reminder sent at 2026-12-31T09:00"]
    assert service.clock is container.resolve(Clock)  # type: ignore[type-abstract]


def test_cqrs_separates_writes_from_reads() -> None:
    commands, queries = cqrs.build()
    commands.dispatch(cqrs.CreateProduct("P1", "Pen", 2.0))
    commands.dispatch(cqrs.ChangePrice("P1", 3.0))
    assert queries.ask(cqrs.GetCatalog()) == [("P1", "Pen", 3.0)]
    assert queries.ask(cqrs.GetPriceHistory("P1")) == [2.0, 3.0]
    with pytest.raises(ValueError):
        commands.dispatch(cqrs.CreateProduct("P1", "Duplicate", 1.0))


def test_event_sourcing_rebuilds_state_and_detects_conflicts() -> None:
    store = EventStore()
    account = BankAccount("a")
    account.open("alice")
    account.deposit(50)
    account.withdraw(20)
    account.save(store)
    rebuilt = BankAccount.from_history("a", store.load("a"))
    assert (rebuilt.owner, rebuilt.balance, rebuilt.version) == ("alice", 30, 3)
    stale = BankAccount.from_history("a", store.load("a")[:1])
    stale.deposit(1)
    with pytest.raises(ConcurrencyError):
        stale.save(store)


def _broken_subscriber(topic: str, message: dict[str, object]) -> None:
    raise RuntimeError("boom")


def test_pub_sub_wildcards_and_dead_letters() -> None:
    broker = MessageBroker()
    got: list[str] = []
    broker.subscribe("orders.*", lambda t, m: got.append(t))
    broker.subscribe("orders.created", _broken_subscriber)
    assert broker.publish("orders.created", {}) == 1
    assert broker.publish("users.created", {}) == 0
    assert got == ["orders.created"]
    assert broker.dead_letters[0][0] == "orders.created"


def test_mvc_controller_updates_model_and_view_renders() -> None:
    view = TextView()
    controller = TaskController(TaskModel(), view)
    controller.handle("add a")
    controller.handle("done 1")
    controller.handle("done 9")
    assert view.screens[1] == "tasks: [x] a"
    assert view.screens[2].startswith("error:")


def test_null_object_needs_no_none_checks() -> None:
    assert PaymentService().pay(5) == "charged 5"
    logger = ListLogger()
    PaymentService(logger).pay(5)
    assert logger.messages == ["charging 5"]


def test_object_pool_reuses_and_bounds_objects() -> None:
    pool = Pool(max_size=1)
    with pool.acquire() as first:
        first.execute("x")
        with pytest.raises(PoolExhausted), pool.acquire(timeout=0.01):
            pass
    with pool.acquire() as second:
        assert second is first
        assert second.queries == []
    assert pool.created == 1
