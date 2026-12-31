"""Flyweight.

Intent: use sharing to support large numbers of fine-grained objects efficiently.

Each ``Tree`` keeps only its extrinsic state (position); the heavy intrinsic state (species,
colour, texture) lives in a shared ``TreeType`` handed out by ``TreeTypeFactory``.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TreeType:
    species: str
    colour: str
    texture: str

    def draw(self, x: int, y: int) -> str:
        return f"{self.species} ({self.colour}) at ({x}, {y})"


class TreeTypeFactory:
    def __init__(self) -> None:
        self._types: dict[tuple[str, str, str], TreeType] = {}

    def get(self, species: str, colour: str, texture: str) -> TreeType:
        key = (species, colour, texture)
        if key not in self._types:
            self._types[key] = TreeType(species, colour, texture)
        return self._types[key]

    def __len__(self) -> int:
        return len(self._types)


@dataclass(frozen=True)
class Tree:
    x: int
    y: int
    kind: TreeType


class Forest:
    def __init__(self, factory: TreeTypeFactory) -> None:
        self._factory = factory
        self.trees: list[Tree] = []

    def plant(self, x: int, y: int, species: str, colour: str, texture: str) -> None:
        self.trees.append(Tree(x, y, self._factory.get(species, colour, texture)))


def demo() -> list[str]:
    factory = TreeTypeFactory()
    forest = Forest(factory)
    species = [
        ("oak", "green", "rough"),
        ("pine", "dark green", "needles"),
        ("birch", "white", "smooth"),
    ]
    for i in range(10_000):
        forest.plant(i % 100, i // 100, *species[i % len(species)])
    return [
        f"trees planted: {len(forest.trees)}",
        f"shared tree types: {len(factory)}",
        f"first tree: {forest.trees[0].kind.draw(forest.trees[0].x, forest.trees[0].y)}",
    ]
