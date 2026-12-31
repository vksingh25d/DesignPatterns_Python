"""Command.

Intent: encapsulate a request as an object, letting you parameterise clients with requests,
queue or log them, and support undoable operations.

``Editor`` is the receiver, ``InsertText``/``DeleteText`` are commands and ``CommandHistory``
is the invoker providing undo/redo.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class Editor:
    def __init__(self) -> None:
        self.text = ""


class Command(ABC):
    @abstractmethod
    def execute(self) -> None: ...

    @abstractmethod
    def undo(self) -> None: ...


class InsertText(Command):
    def __init__(self, editor: Editor, text: str) -> None:
        self._editor = editor
        self._text = text

    def execute(self) -> None:
        self._editor.text += self._text

    def undo(self) -> None:
        self._editor.text = self._editor.text[: -len(self._text)]


class DeleteText(Command):
    def __init__(self, editor: Editor, count: int) -> None:
        self._editor = editor
        self._count = count
        self._deleted = ""

    def execute(self) -> None:
        self._deleted = self._editor.text[-self._count :]
        self._editor.text = self._editor.text[: -self._count]

    def undo(self) -> None:
        self._editor.text += self._deleted


class CommandHistory:
    def __init__(self) -> None:
        self._done: list[Command] = []
        self._undone: list[Command] = []

    def run(self, command: Command) -> None:
        command.execute()
        self._done.append(command)
        self._undone.clear()

    def undo(self) -> bool:
        if not self._done:
            return False
        command = self._done.pop()
        command.undo()
        self._undone.append(command)
        return True

    def redo(self) -> bool:
        if not self._undone:
            return False
        command = self._undone.pop()
        command.execute()
        self._done.append(command)
        return True


def demo() -> list[str]:
    editor = Editor()
    history = CommandHistory()
    lines = []
    history.run(InsertText(editor, "Hello"))
    history.run(InsertText(editor, ", world"))
    lines.append(f"after inserts: {editor.text!r}")
    history.run(DeleteText(editor, 7))
    lines.append(f"after delete:  {editor.text!r}")
    history.undo()
    lines.append(f"after undo:    {editor.text!r}")
    history.undo()
    lines.append(f"after undo:    {editor.text!r}")
    history.redo()
    lines.append(f"after redo:    {editor.text!r}")
    return lines
