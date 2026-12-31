"""Strangler Fig.

Intent: migrate a legacy system incrementally. A routing facade sends each feature to the new
implementation once it has been migrated (optionally for a percentage of users) and to the
legacy system otherwise, until the legacy system can be removed.
"""

from __future__ import annotations

import zlib
from collections.abc import Callable
from dataclasses import dataclass, field

Handler = Callable[[str, str], str]


def legacy_monolith(feature: str, user: str) -> str:
    return f"legacy {feature} for {user}"


def new_invoicing(feature: str, user: str) -> str:
    return f"new invoicing service for {user}"


def new_catalog(feature: str, user: str) -> str:
    return f"new catalog service for {user}"


@dataclass
class StranglerFacade:
    legacy: Handler
    migrated: dict[str, tuple[Handler, int]] = field(default_factory=dict)

    def migrate(self, feature: str, handler: Handler, rollout_percent: int = 100) -> None:
        self.migrated[feature] = (handler, rollout_percent)

    def handle(self, feature: str, user: str) -> str:
        if feature in self.migrated:
            handler, percent = self.migrated[feature]
            if zlib.crc32(f"{feature}:{user}".encode()) % 100 < percent:
                return handler(feature, user)
        return self.legacy(feature, user)


def demo() -> list[str]:
    facade = StranglerFacade(legacy=legacy_monolith)
    facade.migrate("invoicing", new_invoicing)
    facade.migrate("catalog", new_catalog, rollout_percent=50)
    lines = [facade.handle(feature, "alice") for feature in ("invoicing", "reporting")]
    catalog = [facade.handle("catalog", f"user{i}") for i in range(10)]
    new_count = sum(r.startswith("new") for r in catalog)
    lines.append(f"catalog at 50% rollout: {new_count}/10 users on the new service")
    return lines
