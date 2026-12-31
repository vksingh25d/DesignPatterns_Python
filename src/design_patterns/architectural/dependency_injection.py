"""Dependency Injection.

Intent: give an object its collaborators from the outside (constructor injection) instead of
having it construct them, so implementations can be swapped (e.g. fakes in tests).

``Container`` resolves constructor parameters from their type hints and supports singleton and
transient lifetimes.
"""

from __future__ import annotations

import inspect
from collections.abc import Callable
from typing import Any, Protocol, TypeVar, cast, get_type_hints

T = TypeVar("T")


class Container:
    def __init__(self) -> None:
        self._providers: dict[type[Any], Callable[[], Any]] = {}

    def register(
        self, interface: type[T], implementation: type[Any], *, singleton: bool = False
    ) -> None:
        if singleton:
            instance: list[Any] = []

            def provider() -> Any:
                if not instance:
                    instance.append(self._build(implementation))
                return instance[0]

            self._providers[interface] = provider
        else:
            self._providers[interface] = lambda: self._build(implementation)

    def register_instance(self, interface: type[T], instance: T) -> None:
        self._providers[interface] = lambda: instance

    def resolve(self, interface: type[T]) -> T:
        if interface in self._providers:
            return cast(T, self._providers[interface]())
        return self._build(interface)

    def _build(self, cls: type[T]) -> T:
        hints = get_type_hints(cls.__init__)
        params = inspect.signature(cls.__init__).parameters
        kwargs = {
            name: self.resolve(hints[name])
            for name in params
            if name != "self" and name in hints and params[name].default is inspect.Parameter.empty
        }
        return cls(**kwargs)


class Clock(Protocol):
    def now(self) -> str: ...


class Notifier(Protocol):
    def send(self, to: str, text: str) -> str: ...


class FixedClock:
    def now(self) -> str:
        return "2026-12-31T09:00"


class EmailNotifier:
    def send(self, to: str, text: str) -> str:
        return f"email {to}: {text}"


class FakeNotifier:
    def __init__(self) -> None:
        self.sent: list[str] = []

    def send(self, to: str, text: str) -> str:
        self.sent.append(text)
        return f"fake {to}: {text}"


class ReminderService:
    def __init__(self, clock: Clock, notifier: Notifier) -> None:
        self.clock = clock
        self.notifier = notifier

    def remind(self, user: str) -> str:
        return self.notifier.send(user, f"reminder sent at {self.clock.now()}")


def demo() -> list[str]:
    container = Container()
    container.register(Clock, FixedClock, singleton=True)  # type: ignore[type-abstract]
    container.register(Notifier, EmailNotifier)  # type: ignore[type-abstract]
    prod = container.resolve(ReminderService)

    test_container = Container()
    test_container.register(Clock, FixedClock)  # type: ignore[type-abstract]
    fake = FakeNotifier()
    test_container.register_instance(Notifier, fake)  # type: ignore[type-abstract]
    test = test_container.resolve(ReminderService)
    return [
        f"production wiring: {prod.remind('alice')}",
        f"test wiring:       {test.remind('alice')}",
        f"clock is a singleton: {container.resolve(Clock) is container.resolve(Clock)}",  # type: ignore[type-abstract]
    ]
