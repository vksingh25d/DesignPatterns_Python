"""Mediator.

Intent: define an object that encapsulates how a set of objects interact, promoting loose
coupling by keeping objects from referring to each other explicitly.

``ChatRoom`` routes messages; ``User`` objects only know the room, never each other.
"""

from __future__ import annotations


class ChatRoom:
    def __init__(self) -> None:
        self._users: dict[str, User] = {}

    def join(self, user: User) -> None:
        self.broadcast("system", f"{user.name} joined")
        self._users[user.name] = user
        user.room = self

    def broadcast(self, sender: str, text: str) -> None:
        for name, user in self._users.items():
            if name != sender:
                user.receive(sender, text)

    def direct(self, sender: str, recipient: str, text: str) -> None:
        if recipient not in self._users:
            self._users[sender].receive("system", f"{recipient} is not in the room")
            return
        self._users[recipient].receive(sender, f"(private) {text}")


class User:
    def __init__(self, name: str) -> None:
        self.name = name
        self.room: ChatRoom | None = None
        self.inbox: list[str] = []

    def say(self, text: str) -> None:
        if self.room is None:
            raise RuntimeError(f"{self.name} has not joined a room")
        self.room.broadcast(self.name, text)

    def whisper(self, recipient: str, text: str) -> None:
        if self.room is None:
            raise RuntimeError(f"{self.name} has not joined a room")
        self.room.direct(self.name, recipient, text)

    def receive(self, sender: str, text: str) -> None:
        self.inbox.append(f"{sender}: {text}")


def demo() -> list[str]:
    room = ChatRoom()
    alice, bob, carol = User("alice"), User("bob"), User("carol")
    for user in (alice, bob, carol):
        room.join(user)
    alice.say("standup in 5")
    bob.whisper("carol", "can you take notes?")
    return [f"{u.name} inbox: {u.inbox}" for u in (alice, bob, carol)]
