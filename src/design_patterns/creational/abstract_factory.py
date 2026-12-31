"""Abstract Factory.

Intent: provide an interface for creating families of related objects without specifying
their concrete classes.

Use it when a system must stay independent of how its products are created and must use one
consistent family at a time (here: a light or dark UI theme).
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class Button(ABC):
    @abstractmethod
    def render(self) -> str: ...


class Checkbox(ABC):
    @abstractmethod
    def render(self, checked: bool) -> str: ...


class LightButton(Button):
    def render(self) -> str:
        return "[ Light button ]"


class DarkButton(Button):
    def render(self) -> str:
        return "[ Dark button ]"


class LightCheckbox(Checkbox):
    def render(self, checked: bool) -> str:
        return f"({'x' if checked else ' '}) light checkbox"


class DarkCheckbox(Checkbox):
    def render(self, checked: bool) -> str:
        return f"({'x' if checked else ' '}) dark checkbox"


class WidgetFactory(ABC):
    """The abstract factory: one creation method per product in the family."""

    @abstractmethod
    def create_button(self) -> Button: ...

    @abstractmethod
    def create_checkbox(self) -> Checkbox: ...


class LightThemeFactory(WidgetFactory):
    def create_button(self) -> Button:
        return LightButton()

    def create_checkbox(self) -> Checkbox:
        return LightCheckbox()


class DarkThemeFactory(WidgetFactory):
    def create_button(self) -> Button:
        return DarkButton()

    def create_checkbox(self) -> Checkbox:
        return DarkCheckbox()


def render_settings_page(factory: WidgetFactory) -> list[str]:
    """Client code: only knows the abstract factory and abstract products."""
    return [factory.create_button().render(), factory.create_checkbox().render(checked=True)]


def demo() -> list[str]:
    lines: list[str] = []
    for factory in (LightThemeFactory(), DarkThemeFactory()):
        lines.append(f"{type(factory).__name__}:")
        lines.extend(f"  {widget}" for widget in render_settings_page(factory))
    return lines
