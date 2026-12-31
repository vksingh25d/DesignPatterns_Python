"""Observer.

Intent: define a one-to-many dependency so that when one object changes state, all its
dependents are notified and updated automatically.

``StockTicker`` (subject) notifies any callable observer; observers can unsubscribe.
"""

from __future__ import annotations

from collections.abc import Callable

PriceListener = Callable[[str, float], None]


class StockTicker:
    def __init__(self) -> None:
        self._observers: list[PriceListener] = []
        self._prices: dict[str, float] = {}

    def subscribe(self, listener: PriceListener) -> Callable[[], None]:
        self._observers.append(listener)
        return lambda: self._observers.remove(listener)

    def update_price(self, symbol: str, price: float) -> None:
        if self._prices.get(symbol) == price:
            return
        self._prices[symbol] = price
        for observer in list(self._observers):
            observer(symbol, price)


class PriceDisplay:
    def __init__(self) -> None:
        self.lines: list[str] = []

    def __call__(self, symbol: str, price: float) -> None:
        self.lines.append(f"display: {symbol} = {price:.2f}")


class PriceAlert:
    def __init__(self, symbol: str, threshold: float) -> None:
        self.symbol = symbol
        self.threshold = threshold
        self.alerts: list[str] = []

    def __call__(self, symbol: str, price: float) -> None:
        if symbol == self.symbol and price >= self.threshold:
            self.alerts.append(f"alert: {symbol} crossed {self.threshold:.2f} ({price:.2f})")


def demo() -> list[str]:
    ticker = StockTicker()
    display = PriceDisplay()
    alert = PriceAlert("GSK", 15.0)
    unsubscribe_display = ticker.subscribe(display)
    ticker.subscribe(alert)
    ticker.update_price("GSK", 14.2)
    ticker.update_price("GSK", 15.1)
    unsubscribe_display()
    ticker.update_price("GSK", 15.6)
    return display.lines + alert.alerts
