"""Service Discovery (client-side, with health checks).

Intent: let clients find network locations of service instances that come and go. Instances
register with a ``ServiceRegistry`` and heartbeat; entries whose heartbeat is older than the TTL
are treated as dead; the client load-balances (round robin) across healthy instances.
"""

from __future__ import annotations

import itertools
import time
from collections.abc import Callable
from dataclasses import dataclass


@dataclass
class Instance:
    service: str
    address: str
    last_heartbeat: float


class ServiceRegistry:
    def __init__(self, ttl: float = 30.0, clock: Callable[[], float] = time.monotonic) -> None:
        self._ttl = ttl
        self._clock = clock
        self._instances: dict[tuple[str, str], Instance] = {}

    def register(self, service: str, address: str) -> None:
        self._instances[(service, address)] = Instance(service, address, self._clock())

    heartbeat = register

    def deregister(self, service: str, address: str) -> None:
        self._instances.pop((service, address), None)

    def healthy(self, service: str) -> list[str]:
        now = self._clock()
        return sorted(
            i.address
            for i in self._instances.values()
            if i.service == service and now - i.last_heartbeat < self._ttl
        )


class DiscoveryClient:
    def __init__(self, registry: ServiceRegistry) -> None:
        self._registry = registry
        self._counter = itertools.count()

    def resolve(self, service: str) -> str:
        instances = self._registry.healthy(service)
        if not instances:
            raise LookupError(f"no healthy instance of {service}")
        return instances[next(self._counter) % len(instances)]


def demo() -> list[str]:
    now = [0.0]
    registry = ServiceRegistry(ttl=30, clock=lambda: now[0])
    client = DiscoveryClient(registry)
    for address in ("10.0.0.1:8080", "10.0.0.2:8080", "10.0.0.3:8080"):
        registry.register("orders", address)
    lines = [f"round robin: {[client.resolve('orders') for _ in range(4)]}"]
    now[0] = 25
    registry.heartbeat("orders", "10.0.0.1:8080")
    registry.heartbeat("orders", "10.0.0.3:8080")
    now[0] = 40
    lines.append(f"after 10.0.0.2 missed heartbeats: {registry.healthy('orders')}")
    registry.deregister("orders", "10.0.0.3:8080")
    lines.append(f"after 10.0.0.3 deregistered: {[client.resolve('orders') for _ in range(2)]}")
    try:
        client.resolve("payments")
    except LookupError as exc:
        lines.append(str(exc))
    return lines
