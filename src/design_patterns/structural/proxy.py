"""Proxy.

Intent: provide a surrogate or placeholder for another object to control access to it.

``WeatherProxy`` implements the same interface as the real service and adds lazy creation,
caching and an access check, without the client noticing.
"""

from __future__ import annotations

from typing import Protocol


class WeatherService(Protocol):
    def forecast(self, city: str) -> str: ...


class RemoteWeatherService:
    """Pretend this performs an expensive network call."""

    def __init__(self) -> None:
        self.calls = 0

    def forecast(self, city: str) -> str:
        self.calls += 1
        return f"{city}: 18C, light rain"


class WeatherProxy:
    def __init__(self, allowed_cities: set[str]) -> None:
        self._real: RemoteWeatherService | None = None
        self._cache: dict[str, str] = {}
        self._allowed = allowed_cities

    @property
    def real(self) -> RemoteWeatherService:
        if self._real is None:
            self._real = RemoteWeatherService()
        return self._real

    def forecast(self, city: str) -> str:
        if city not in self._allowed:
            raise PermissionError(f"forecasts for {city} are not licensed")
        if city not in self._cache:
            self._cache[city] = self.real.forecast(city)
        return self._cache[city]


def demo() -> list[str]:
    proxy = WeatherProxy({"London", "Paris"})
    service: WeatherService = proxy
    lines = [service.forecast("London"), service.forecast("London"), service.forecast("Paris")]
    try:
        service.forecast("Tokyo")
    except PermissionError as exc:
        lines.append(f"denied: {exc}")
    lines.append(f"real service calls: {proxy.real.calls}")
    return lines
