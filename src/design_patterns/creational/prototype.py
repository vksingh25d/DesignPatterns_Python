"""Prototype.

Intent: specify the kinds of objects to create using a prototypical instance, and create new
objects by copying it.

A ``PrototypeRegistry`` stores pre-configured documents; ``clone`` deep-copies them so the
copies never share mutable state with the prototype.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Document:
    title: str
    body: str
    tags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def clone(self, **overrides: Any) -> Document:
        duplicate = copy.deepcopy(self)
        for key, value in overrides.items():
            setattr(duplicate, key, value)
        return duplicate


class PrototypeRegistry:
    def __init__(self) -> None:
        self._prototypes: dict[str, Document] = {}

    def register(self, name: str, prototype: Document) -> None:
        self._prototypes[name] = prototype

    def create(self, name: str, **overrides: Any) -> Document:
        return self._prototypes[name].clone(**overrides)


def demo() -> list[str]:
    registry = PrototypeRegistry()
    registry.register(
        "invoice",
        Document("Invoice", "Amount due: {amount}", ["finance"], {"template_version": 3}),
    )
    first = registry.create("invoice", title="Invoice #1001")
    second = registry.create("invoice", title="Invoice #1002")
    first.tags.append("paid")
    return [
        f"{first.title}: tags={first.tags} metadata={first.metadata}",
        f"{second.title}: tags={second.tags} (independent copy)",
    ]
