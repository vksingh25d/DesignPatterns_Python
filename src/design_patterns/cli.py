"""Command line entry point: ``design-patterns list`` and ``design-patterns run <pattern>``."""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from design_patterns.catalog import CATALOG, CATEGORIES, Pattern, find


def _print_list(category: str | None) -> None:
    for cat in CATEGORIES:
        if category and cat.lower() != category.lower():
            continue
        print(f"{cat}:")
        for p in CATALOG:
            if p.category == cat:
                print(f"  {p.slug:<26} {p.name} - {p.summary}")


def _run(pattern: Pattern) -> None:
    print(f"=== {pattern.name} ({pattern.category}) ===")
    for line in pattern.run():
        print(line)
    print()


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="design-patterns", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    list_cmd = sub.add_parser("list", help="list every pattern")
    list_cmd.add_argument("--category", choices=[c.lower() for c in CATEGORIES])
    run_cmd = sub.add_parser("run", help="run a pattern's demo")
    run_cmd.add_argument("pattern", nargs="?", help="pattern slug, e.g. circuit_breaker")
    run_cmd.add_argument("--all", action="store_true", help="run every demo")
    args = parser.parse_args(argv)

    if args.command == "list":
        _print_list(args.category)
        return 0
    if args.all:
        for p in CATALOG:
            _run(p)
        return 0
    if not args.pattern:
        parser.error("run needs a pattern slug or --all")
    try:
        _run(find(args.pattern))
    except KeyError as exc:
        parser.error(str(exc.args[0]))
    return 0
