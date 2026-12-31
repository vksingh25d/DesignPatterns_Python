from __future__ import annotations

import threading

from design_patterns.creational.abstract_factory import (
    DarkThemeFactory,
    LightThemeFactory,
    render_settings_page,
)
from design_patterns.creational.builder import QueryBuilder, ReportDirector
from design_patterns.creational.factory_method import AirLogistics, RoadLogistics, SeaLogistics
from design_patterns.creational.prototype import Document, PrototypeRegistry
from design_patterns.creational.singleton import AppConfig


def test_abstract_factory_keeps_product_families_consistent() -> None:
    light = " ".join(render_settings_page(LightThemeFactory())).lower()
    dark = " ".join(render_settings_page(DarkThemeFactory())).lower()
    assert "light" in light and "dark" not in light
    assert "dark" in dark and "light" not in dark


def test_builder_builds_sql_step_by_step() -> None:
    query = QueryBuilder().select("id", "name").from_("users").where("active = 1").limit(5).build()
    sql = query.to_sql()
    assert sql.startswith("SELECT id, name FROM users")
    assert "WHERE active = 1" in sql and "LIMIT 5" in sql


def test_builder_director_reuses_construction_steps() -> None:
    sql = ReportDirector().top_customers(QueryBuilder(), 3).to_sql()
    assert "LIMIT 3" in sql


def test_factory_method_subclasses_choose_the_product() -> None:
    results = [c().plan_delivery("box") for c in (RoadLogistics, SeaLogistics, AirLogistics)]
    assert len(set(results)) == 3
    assert all("box" in r for r in results)


def test_prototype_clones_are_deep_copies() -> None:
    registry = PrototypeRegistry()
    registry.register("invoice", Document("Invoice", "body", tags=["finance"]))
    a = registry.create("invoice", title="Invoice #1")
    b = registry.create("invoice")
    a.tags.append("paid")
    assert a.title == "Invoice #1" and b.title == "Invoice"
    assert b.tags == ["finance"]


def test_singleton_is_shared_across_threads() -> None:
    seen: list[AppConfig] = []
    threads = [threading.Thread(target=lambda: seen.append(AppConfig())) for _ in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert all(c is AppConfig() for c in seen)
