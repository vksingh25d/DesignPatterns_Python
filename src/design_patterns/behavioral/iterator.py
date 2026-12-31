"""Iterator.

Intent: provide a way to access the elements of an aggregate object sequentially without
exposing its underlying representation.

Python bakes the pattern into the language (``__iter__``/``__next__``). ``BinaryTree`` offers
an explicit in-order iterator class and a generator-based breadth-first traversal.
"""

from __future__ import annotations

from collections import deque
from collections.abc import Iterator
from dataclasses import dataclass


@dataclass
class TreeNode:
    value: int
    left: TreeNode | None = None
    right: TreeNode | None = None


class InOrderIterator:
    """Explicit iterator object holding its own traversal state (a stack)."""

    def __init__(self, root: TreeNode | None) -> None:
        self._stack: list[TreeNode] = []
        self._push_left(root)

    def _push_left(self, node: TreeNode | None) -> None:
        while node is not None:
            self._stack.append(node)
            node = node.left

    def __iter__(self) -> InOrderIterator:
        return self

    def __next__(self) -> int:
        if not self._stack:
            raise StopIteration
        node = self._stack.pop()
        self._push_left(node.right)
        return node.value


class BinaryTree:
    def __init__(self) -> None:
        self.root: TreeNode | None = None

    def insert(self, value: int) -> None:
        if self.root is None:
            self.root = TreeNode(value)
            return
        node = self.root
        while True:
            if value < node.value:
                if node.left is None:
                    node.left = TreeNode(value)
                    return
                node = node.left
            else:
                if node.right is None:
                    node.right = TreeNode(value)
                    return
                node = node.right

    def __iter__(self) -> Iterator[int]:
        return InOrderIterator(self.root)

    def breadth_first(self) -> Iterator[int]:
        queue: deque[TreeNode] = deque([self.root] if self.root else [])
        while queue:
            node = queue.popleft()
            yield node.value
            queue.extend(child for child in (node.left, node.right) if child is not None)


def demo() -> list[str]:
    tree = BinaryTree()
    for value in (50, 30, 70, 20, 40, 60, 80):
        tree.insert(value)
    return [f"in-order:      {list(tree)}", f"breadth-first: {list(tree.breadth_first())}"]
