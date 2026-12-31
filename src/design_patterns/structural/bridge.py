"""Bridge.

Intent: decouple an abstraction from its implementation so the two can vary independently.

``Notification`` (abstraction) has refined kinds such as ``AlertNotification``; ``Channel``
(implementation) has ``EmailChannel`` and ``SmsChannel``. Any notification kind can use any
channel without a class per combination.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class Channel(ABC):
    @abstractmethod
    def send(self, recipient: str, text: str) -> str: ...


class EmailChannel(Channel):
    def send(self, recipient: str, text: str) -> str:
        return f"email to {recipient}: {text}"


class SmsChannel(Channel):
    def send(self, recipient: str, text: str) -> str:
        return f"sms to {recipient}: {text[:40]}"


class Notification:
    def __init__(self, channel: Channel) -> None:
        self.channel = channel

    def format(self, message: str) -> str:
        return message

    def notify(self, recipient: str, message: str) -> str:
        return self.channel.send(recipient, self.format(message))


class AlertNotification(Notification):
    def format(self, message: str) -> str:
        return f"[ALERT] {message.upper()}"


class ReminderNotification(Notification):
    def format(self, message: str) -> str:
        return f"Reminder: {message}"


def demo() -> list[str]:
    lines = []
    for kind in (AlertNotification, ReminderNotification):
        for channel in (EmailChannel(), SmsChannel()):
            lines.append(kind(channel).notify("alice", "disk usage at 91%"))
    return lines
