from __future__ import annotations

from decimal import Decimal

import pytest

from design_patterns.behavioral.chain_of_responsibility import Ticket, build_chain
from design_patterns.behavioral.command import CommandHistory, DeleteText, Editor, InsertText
from design_patterns.behavioral.interpreter import evaluate
from design_patterns.behavioral.iterator import BinaryTree
from design_patterns.behavioral.mediator import ChatRoom, User
from design_patterns.behavioral.memento import Editor as MementoEditor
from design_patterns.behavioral.memento import History
from design_patterns.behavioral.observer import PriceAlert, PriceDisplay, StockTicker
from design_patterns.behavioral.state import Document, Draft, Moderation, Published
from design_patterns.behavioral.strategy import BulkDiscount, Checkout, PercentageDiscount
from design_patterns.behavioral.template_method import CsvReport
from design_patterns.behavioral.visitor import AreaVisitor, Circle, Rectangle, SvgExportVisitor


@pytest.mark.parametrize(
    ("ticket", "handler"),
    [
        (Ticket("Reset password", 1), "FaqBot"),
        (Ticket("Invoice question", 2), "FirstLineSupport"),
        (Ticket("API returns 500", 3), "Engineering"),
        (Ticket("Data breach", 4), "Manager"),
    ],
)
def test_chain_escalates_to_first_capable_handler(ticket: Ticket, handler: str) -> None:
    assert build_chain().handle(ticket).startswith(handler)


def test_command_undo_and_redo() -> None:
    editor = Editor()
    history = CommandHistory()
    history.run(InsertText(editor, "hello world"))
    history.run(DeleteText(editor, 6))
    assert editor.text == "hello"
    assert history.undo() and editor.text == "hello world"
    assert history.redo() and editor.text == "hello"


@pytest.mark.parametrize(
    ("source", "expected"),
    [("1 + 2 * 3", 7), ("(1 + 2) * 3", 9), ("price * qty - 1", 19), ("10 / 4", 2.5)],
)
def test_interpreter_evaluates_expressions(source: str, expected: float) -> None:
    assert evaluate(source, {"price": 5, "qty": 4}) == expected


def test_iterator_traversals() -> None:
    tree = BinaryTree()
    for v in (5, 3, 8, 1, 4):
        tree.insert(v)
    assert list(tree) == [1, 3, 4, 5, 8]
    assert list(tree.breadth_first()) == [5, 3, 8, 1, 4]


def test_mediator_routes_messages() -> None:
    room = ChatRoom()
    alice, bob, carol = User("alice"), User("bob"), User("carol")
    for user in (alice, bob, carol):
        room.join(user)
    alice.say("hi all")
    alice.whisper("bob", "psst")
    assert any("hi all" in m for m in bob.inbox) and any("hi all" in m for m in carol.inbox)
    assert any("psst" in m for m in bob.inbox)
    assert not any("psst" in m for m in carol.inbox)
    assert not any("hi all" in m for m in alice.inbox)


def test_memento_restores_previous_state() -> None:
    editor = MementoEditor()
    history = History(editor)
    editor.type("v1")
    history.checkpoint()
    editor.type(" v2")
    assert history.rollback()
    assert editor.content == "v1"


def test_observer_notifies_and_unsubscribes() -> None:
    ticker = StockTicker()
    display = PriceDisplay()
    alert = PriceAlert("ACME", 100)
    unsubscribe = ticker.subscribe(display)
    ticker.subscribe(alert)
    ticker.update_price("ACME", 120)
    unsubscribe()
    ticker.update_price("ACME", 130)
    assert len(display.lines) == 1
    assert len(alert.alerts) == 2


def test_state_transitions_depend_on_current_state() -> None:
    doc = Document()
    assert isinstance(doc.state, Draft)
    doc.publish("author")
    assert isinstance(doc.state, Moderation)
    doc.publish("author")
    assert isinstance(doc.state, Moderation)
    doc.reject("moderator")
    assert isinstance(doc.state, Draft)
    doc.publish("admin")
    assert isinstance(doc.state, Published)


def test_strategies_are_interchangeable() -> None:
    prices = [Decimal("40"), Decimal("80")]
    assert Checkout().total(prices) == Decimal("120")
    assert Checkout(PercentageDiscount(10)).total(prices) == Decimal("108")
    assert Checkout(BulkDiscount(Decimal("100"), Decimal("15"))).total(prices) == Decimal("105")


def test_template_method_skips_invalid_rows() -> None:
    assert CsvReport().generate("id,amount\n1,10\n2,-5\n3,2.5\n") == (
        "CsvReport: 2 rows, total 12.50"
    )


def test_visitor_adds_operations_without_changing_shapes() -> None:
    shapes = [Circle(1), Rectangle(2, 3)]
    assert sum(s.accept(AreaVisitor()) for s in shapes) == pytest.approx(3.14159 + 6, rel=1e-4)
    svg = [s.accept(SvgExportVisitor()) for s in shapes]
    assert svg[0].startswith("<circle") and svg[1].startswith("<rect")
