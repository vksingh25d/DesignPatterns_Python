"""Template Method.

Intent: define the skeleton of an algorithm in an operation, deferring some steps to
subclasses without changing the algorithm's structure.

``DataReport.generate`` fixes the steps parse -> validate -> summarise -> format; subclasses
supply parsing for CSV or JSON and may override the ``validate`` hook.
"""

from __future__ import annotations

import csv
import io
import json
from abc import ABC, abstractmethod

Row = dict[str, float]


class DataReport(ABC):
    def generate(self, raw: str) -> str:
        rows = self.parse(raw)
        rows = [row for row in rows if self.validate(row)]
        total = sum(row["amount"] for row in rows)
        return self.format(len(rows), total)

    @abstractmethod
    def parse(self, raw: str) -> list[Row]: ...

    def validate(self, row: Row) -> bool:
        """Hook: subclasses may override."""
        return row.get("amount", 0) >= 0

    def format(self, count: int, total: float) -> str:
        return f"{type(self).__name__}: {count} rows, total {total:.2f}"


class CsvReport(DataReport):
    def parse(self, raw: str) -> list[Row]:
        return [{"amount": float(r["amount"])} for r in csv.DictReader(io.StringIO(raw))]


class JsonReport(DataReport):
    def parse(self, raw: str) -> list[Row]:
        return [{"amount": float(item["amount"])} for item in json.loads(raw)]

    def validate(self, row: Row) -> bool:
        return super().validate(row) and row["amount"] < 1000


def demo() -> list[str]:
    csv_data = "id,amount\n1,10.5\n2,-3\n3,20\n"
    json_data = json.dumps([{"amount": 5}, {"amount": 5000}, {"amount": 7.25}])
    return [CsvReport().generate(csv_data), JsonReport().generate(json_data)]
