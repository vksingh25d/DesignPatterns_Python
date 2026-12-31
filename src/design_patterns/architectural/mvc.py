"""Model-View-Controller.

Intent: separate an interactive application into the model (data and rules), the view
(presentation) and the controller (input handling that updates the model and picks the view).

The model notifies views when it changes, so the controller never renders anything itself.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field


@dataclass
class Task:
    title: str
    done: bool = False


@dataclass
class TaskModel:
    tasks: list[Task] = field(default_factory=list)
    _listeners: list[Callable[[TaskModel], None]] = field(default_factory=list)

    def on_change(self, listener: Callable[[TaskModel], None]) -> None:
        self._listeners.append(listener)

    def add(self, title: str) -> None:
        if not title.strip():
            raise ValueError("title is required")
        self.tasks.append(Task(title.strip()))
        self._notify()

    def complete(self, index: int) -> None:
        self.tasks[index].done = True
        self._notify()

    def _notify(self) -> None:
        for listener in self._listeners:
            listener(self)


class TextView:
    def __init__(self) -> None:
        self.screens: list[str] = []

    def render(self, model: TaskModel) -> None:
        items = ", ".join(f"[{'x' if t.done else ' '}] {t.title}" for t in model.tasks)
        self.screens.append(f"tasks: {items}")

    def show_error(self, message: str) -> None:
        self.screens.append(f"error: {message}")


class TaskController:
    def __init__(self, model: TaskModel, view: TextView) -> None:
        self.model = model
        self.view = view
        model.on_change(view.render)

    def handle(self, command: str) -> None:
        action, _, arg = command.partition(" ")
        try:
            if action == "add":
                self.model.add(arg)
            elif action == "done":
                self.model.complete(int(arg) - 1)
            else:
                self.view.show_error(f"unknown command {action!r}")
        except (ValueError, IndexError) as exc:
            self.view.show_error(str(exc) or type(exc).__name__)


def demo() -> list[str]:
    view = TextView()
    controller = TaskController(TaskModel(), view)
    for command in ("add write tests", "add ship release", "done 1", "add  ", "archive 2"):
        controller.handle(command)
    return view.screens
