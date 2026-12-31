"""Visitor.

Intent: represent an operation to be performed on the elements of an object structure; a
visitor lets you define a new operation without changing the classes of the elements.

Shapes accept visitors; ``AreaVisitor`` and ``SvgExportVisitor`` add operations without
touching the shape classes (double dispatch via ``accept``).
"""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")


class ShapeVisitor(ABC, Generic[T]):
    @abstractmethod
    def visit_circle(self, circle: Circle) -> T: ...

    @abstractmethod
    def visit_rectangle(self, rect: Rectangle) -> T: ...


class Shape(ABC):
    @abstractmethod
    def accept(self, visitor: ShapeVisitor[T]) -> T: ...


@dataclass(frozen=True)
class Circle(Shape):
    radius: float

    def accept(self, visitor: ShapeVisitor[T]) -> T:
        return visitor.visit_circle(self)


@dataclass(frozen=True)
class Rectangle(Shape):
    width: float
    height: float

    def accept(self, visitor: ShapeVisitor[T]) -> T:
        return visitor.visit_rectangle(self)


class AreaVisitor(ShapeVisitor[float]):
    def visit_circle(self, circle: Circle) -> float:
        return math.pi * circle.radius**2

    def visit_rectangle(self, rect: Rectangle) -> float:
        return rect.width * rect.height


class SvgExportVisitor(ShapeVisitor[str]):
    def visit_circle(self, circle: Circle) -> str:
        return f'<circle r="{circle.radius:g}"/>'

    def visit_rectangle(self, rect: Rectangle) -> str:
        return f'<rect width="{rect.width:g}" height="{rect.height:g}"/>'


def demo() -> list[str]:
    shapes: list[Shape] = [Circle(1.5), Rectangle(2, 3), Circle(0.5)]
    area = AreaVisitor()
    svg = SvgExportVisitor()
    lines = [f"{s.accept(svg)} area={s.accept(area):.2f}" for s in shapes]
    lines.append(f"total area: {sum(s.accept(area) for s in shapes):.2f}")
    return lines
