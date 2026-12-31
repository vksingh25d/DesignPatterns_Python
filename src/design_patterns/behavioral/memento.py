"""Memento.

Intent: without violating encapsulation, capture and externalise an object's internal state so
the object can be restored to it later.

``Editor`` (originator) creates opaque ``EditorMemento`` snapshots; ``History`` (caretaker)
stores them without looking inside.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EditorMemento:
    _content: str
    _cursor: int


class Editor:
    def __init__(self) -> None:
        self.content = ""
        self.cursor = 0

    def type(self, text: str) -> None:
        self.content = self.content[: self.cursor] + text + self.content[self.cursor :]
        self.cursor += len(text)

    def save(self) -> EditorMemento:
        return EditorMemento(self.content, self.cursor)

    def restore(self, memento: EditorMemento) -> None:
        self.content = memento._content
        self.cursor = memento._cursor


class History:
    def __init__(self, editor: Editor) -> None:
        self._editor = editor
        self._snapshots: list[EditorMemento] = []

    def checkpoint(self) -> None:
        self._snapshots.append(self._editor.save())

    def rollback(self) -> bool:
        if not self._snapshots:
            return False
        self._editor.restore(self._snapshots.pop())
        return True


def demo() -> list[str]:
    editor = Editor()
    history = History(editor)
    editor.type("Design ")
    history.checkpoint()
    editor.type("Patterns")
    history.checkpoint()
    editor.type(" are hard!!!")
    lines = [f"current:  {editor.content!r}"]
    history.rollback()
    lines.append(f"rollback: {editor.content!r}")
    history.rollback()
    lines.append(f"rollback: {editor.content!r}")
    return lines
