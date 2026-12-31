"""Composite.

Intent: compose objects into tree structures and let clients treat individual objects and
compositions uniformly.

``File`` (leaf) and ``Directory`` (composite) share the ``Node`` interface, so ``size`` and
``render`` work on a single file or a whole tree.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class Node(ABC):
    def __init__(self, name: str) -> None:
        self.name = name

    @abstractmethod
    def size(self) -> int: ...

    @abstractmethod
    def render(self, indent: int = 0) -> list[str]: ...


class File(Node):
    def __init__(self, name: str, size_bytes: int) -> None:
        super().__init__(name)
        self._size = size_bytes

    def size(self) -> int:
        return self._size

    def render(self, indent: int = 0) -> list[str]:
        return [f"{'  ' * indent}{self.name} ({self._size} B)"]


class Directory(Node):
    def __init__(self, name: str, *children: Node) -> None:
        super().__init__(name)
        self.children: list[Node] = list(children)

    def add(self, node: Node) -> Directory:
        self.children.append(node)
        return self

    def size(self) -> int:
        return sum(child.size() for child in self.children)

    def render(self, indent: int = 0) -> list[str]:
        lines = [f"{'  ' * indent}{self.name}/ ({self.size()} B)"]
        for child in self.children:
            lines.extend(child.render(indent + 1))
        return lines


def demo() -> list[str]:
    root = Directory(
        "project",
        File("README.md", 1200),
        Directory("src", File("app.py", 4300), File("utils.py", 900)),
        Directory("tests", File("test_app.py", 2100)),
    )
    return root.render()
