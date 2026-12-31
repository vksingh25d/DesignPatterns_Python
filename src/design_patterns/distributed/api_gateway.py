"""API Gateway.

Intent: give clients a single entry point that routes requests to backend services and handles
cross-cutting concerns (authentication, rate limiting, request aggregation) in one place.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Request:
    path: str
    token: str | None = None


@dataclass(frozen=True)
class Response:
    status: int
    body: Any


Service = Callable[[str], Any]


def user_service(path: str) -> Any:
    return {"id": path.rsplit("/", 1)[-1], "name": "Alice"}


def order_service(path: str) -> Any:
    return [{"order": "o-1", "total": 40}, {"order": "o-2", "total": 15}]


@dataclass
class ApiGateway:
    routes: dict[str, Service]
    valid_tokens: set[str]
    calls_per_token: int = 5
    _usage: dict[str, int] = field(default_factory=dict)

    def handle(self, request: Request) -> Response:
        if request.token not in self.valid_tokens:
            return Response(401, "unauthorised")
        assert request.token is not None
        self._usage[request.token] = self._usage.get(request.token, 0) + 1
        if self._usage[request.token] > self.calls_per_token:
            return Response(429, "too many requests")
        if request.path.startswith("/dashboard/"):
            return self._aggregate(request.path.rsplit("/", 1)[-1])
        for prefix, service in self.routes.items():
            if request.path.startswith(prefix):
                return Response(200, service(request.path))
        return Response(404, "no route")

    def _aggregate(self, user_id: str) -> Response:
        user = self.routes["/users"](f"/users/{user_id}")
        orders = self.routes["/orders"](f"/orders?user={user_id}")
        return Response(200, {"user": user["name"], "order_count": len(orders)})


def demo() -> list[str]:
    gateway = ApiGateway(
        routes={"/users": user_service, "/orders": order_service},
        valid_tokens={"t-123"},
        calls_per_token=3,
    )
    requests = [
        Request("/users/42"),
        Request("/users/42", "t-123"),
        Request("/dashboard/42", "t-123"),
        Request("/inventory", "t-123"),
        Request("/orders", "t-123"),
    ]
    return [f"{r.path} token={r.token}: {gateway.handle(r)}" for r in requests]
