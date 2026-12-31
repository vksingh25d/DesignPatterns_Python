"""State.

Intent: allow an object to alter its behaviour when its internal state changes; the object will
appear to change its class.

A ``Document`` moves through Draft -> Moderation -> Published; each state object decides what
``publish`` and ``reject`` mean for the role asking.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class DocumentState(ABC):
    name: str

    @abstractmethod
    def publish(self, doc: Document, role: str) -> str: ...

    def reject(self, doc: Document, role: str) -> str:
        return f"nothing to reject in {self.name}"


class Draft(DocumentState):
    name = "draft"

    def publish(self, doc: Document, role: str) -> str:
        if role == "admin":
            doc.state = Published()
            return "admin published the draft directly"
        doc.state = Moderation()
        return "draft sent to moderation"


class Moderation(DocumentState):
    name = "moderation"

    def publish(self, doc: Document, role: str) -> str:
        if role not in ("admin", "moderator"):
            return f"{role} cannot approve; still in moderation"
        doc.state = Published()
        return f"{role} approved and published"

    def reject(self, doc: Document, role: str) -> str:
        doc.state = Draft()
        return f"{role} rejected; back to draft"


class Published(DocumentState):
    name = "published"

    def publish(self, doc: Document, role: str) -> str:
        return "already published"


class Document:
    def __init__(self) -> None:
        self.state: DocumentState = Draft()

    def publish(self, role: str) -> str:
        return self.state.publish(self, role)

    def reject(self, role: str) -> str:
        return self.state.reject(self, role)


def demo() -> list[str]:
    doc = Document()
    steps = [
        ("publish", "author"),
        ("publish", "author"),
        ("reject", "moderator"),
        ("publish", "author"),
        ("publish", "moderator"),
        ("publish", "admin"),
    ]
    lines = []
    for action, role in steps:
        result = doc.publish(role) if action == "publish" else doc.reject(role)
        lines.append(f"{role:>9} {action:<7} -> {result} [state={doc.state.name}]")
    return lines
