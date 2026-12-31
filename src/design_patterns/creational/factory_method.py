"""Factory Method.

Intent: define an interface for creating an object, but let subclasses decide which class to
instantiate.

``Logistics.plan_delivery`` is written against the ``Transport`` interface; each subclass
overrides ``create_transport`` to choose the concrete product.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class Transport(ABC):
    @abstractmethod
    def deliver(self, cargo: str) -> str: ...


class Truck(Transport):
    def deliver(self, cargo: str) -> str:
        return f"Truck delivers {cargo} by road"


class Ship(Transport):
    def deliver(self, cargo: str) -> str:
        return f"Ship delivers {cargo} by sea"


class Drone(Transport):
    def deliver(self, cargo: str) -> str:
        return f"Drone delivers {cargo} by air"


class Logistics(ABC):
    @abstractmethod
    def create_transport(self) -> Transport:
        """The factory method."""

    def plan_delivery(self, cargo: str) -> str:
        transport = self.create_transport()
        return transport.deliver(cargo)


class RoadLogistics(Logistics):
    def create_transport(self) -> Transport:
        return Truck()


class SeaLogistics(Logistics):
    def create_transport(self) -> Transport:
        return Ship()


class AirLogistics(Logistics):
    def create_transport(self) -> Transport:
        return Drone()


def demo() -> list[str]:
    return [
        logistics.plan_delivery("10 pallets")
        for logistics in (RoadLogistics(), SeaLogistics(), AirLogistics())
    ]
