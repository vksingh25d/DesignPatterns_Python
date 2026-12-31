"""Builder.

Intent: separate the construction of a complex object from its representation so the same
construction process can create different representations.

Here a fluent ``QueryBuilder`` assembles an immutable ``Query``; a ``ReportDirector`` knows a
reusable sequence of building steps.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Query:
    table: str
    columns: tuple[str, ...] = ("*",)
    where: tuple[str, ...] = ()
    order_by: str | None = None
    limit: int | None = None

    def to_sql(self) -> str:
        sql = f"SELECT {', '.join(self.columns)} FROM {self.table}"
        if self.where:
            sql += " WHERE " + " AND ".join(self.where)
        if self.order_by:
            sql += f" ORDER BY {self.order_by}"
        if self.limit is not None:
            sql += f" LIMIT {self.limit}"
        return sql


@dataclass
class QueryBuilder:
    _table: str | None = None
    _columns: list[str] = field(default_factory=list)
    _where: list[str] = field(default_factory=list)
    _order_by: str | None = None
    _limit: int | None = None

    def select(self, *columns: str) -> QueryBuilder:
        self._columns.extend(columns)
        return self

    def from_(self, table: str) -> QueryBuilder:
        self._table = table
        return self

    def where(self, condition: str) -> QueryBuilder:
        self._where.append(condition)
        return self

    def order_by(self, column: str) -> QueryBuilder:
        self._order_by = column
        return self

    def limit(self, n: int) -> QueryBuilder:
        if n < 0:
            raise ValueError("limit must be non-negative")
        self._limit = n
        return self

    def build(self) -> Query:
        if not self._table:
            raise ValueError("a query needs a table; call from_() first")
        return Query(
            table=self._table,
            columns=tuple(self._columns) or ("*",),
            where=tuple(self._where),
            order_by=self._order_by,
            limit=self._limit,
        )


class ReportDirector:
    """Encapsulates a standard construction recipe on top of the builder."""

    def top_customers(self, builder: QueryBuilder, n: int) -> Query:
        return (
            builder.select("id", "name", "lifetime_value")
            .from_("customers")
            .where("active = 1")
            .order_by("lifetime_value DESC")
            .limit(n)
            .build()
        )


def demo() -> list[str]:
    adhoc = QueryBuilder().from_("orders").where("status = 'OPEN'").build()
    report = ReportDirector().top_customers(QueryBuilder(), 5)
    return [f"ad-hoc:   {adhoc.to_sql()}", f"director: {report.to_sql()}"]
