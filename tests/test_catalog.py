from __future__ import annotations

import importlib

import pytest

from design_patterns import CATALOG, find
from design_patterns.catalog import CATEGORIES, Pattern
from design_patterns.cli import main


def test_slugs_are_unique() -> None:
    slugs = [p.slug for p in CATALOG]
    assert len(slugs) == len(set(slugs))


def test_all_23_gof_patterns_are_present() -> None:
    gof = [p for p in CATALOG if p.category in ("Creational", "Structural", "Behavioral")]
    assert len(gof) == 23


def test_every_category_has_patterns() -> None:
    assert {p.category for p in CATALOG} == set(CATEGORIES)


@pytest.mark.parametrize("pattern", CATALOG, ids=lambda p: p.slug)
def test_every_demo_runs_and_returns_lines(pattern: Pattern) -> None:
    module = importlib.import_module(pattern.module)
    assert module.__doc__, f"{pattern.module} needs an intent docstring"
    lines = pattern.run()
    assert lines
    assert all(isinstance(line, str) and line for line in lines)


def test_find_normalises_names() -> None:
    assert find("Circuit-Breaker").slug == "circuit_breaker"
    assert find("chain of responsibility").slug == "chain_of_responsibility"


def test_find_unknown_pattern() -> None:
    with pytest.raises(KeyError):
        find("no_such_pattern")


def test_cli_list_filters_by_category(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["list", "--category", "resilience"]) == 0
    out = capsys.readouterr().out
    assert "circuit_breaker" in out
    assert "singleton" not in out


def test_cli_run_single_pattern(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["run", "saga-orchestration"]) == 0
    assert "Saga (Orchestration)" in capsys.readouterr().out


def test_cli_run_all(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["run", "--all"]) == 0
    out = capsys.readouterr().out
    assert out.count("=== ") == len(CATALOG)


def test_cli_rejects_unknown_pattern() -> None:
    with pytest.raises(SystemExit) as exc:
        main(["run", "nope"])
    assert exc.value.code == 2
