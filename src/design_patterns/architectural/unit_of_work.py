"""Unit of Work.

Intent: maintain a list of objects affected by a business transaction and coordinate writing
out the changes atomically.

``UnitOfWork`` is a context manager: it stages inserts/updates/deletes and commits them to
the ``Database`` all at once, or discards them if the block raises.
"""

from __future__ import annotations

from types import TracebackType


class Database:
    def __init__(self) -> None:
        self.tables: dict[str, dict[str, dict[str, object]]] = {}
        self.commits = 0

    def apply(self, ops: list[tuple[str, str, str, dict[str, object] | None]]) -> None:
        staged = {t: dict(rows) for t, rows in self.tables.items()}
        for op, table, key, row in ops:
            rows = staged.setdefault(table, {})
            if op == "delete":
                rows.pop(key, None)
            else:
                assert row is not None
                rows[key] = row
        self.tables = staged
        self.commits += 1


class UnitOfWork:
    def __init__(self, db: Database) -> None:
        self._db = db
        self._ops: list[tuple[str, str, str, dict[str, object] | None]] = []
        self.committed = False

    def register_new(self, table: str, key: str, row: dict[str, object]) -> None:
        self._ops.append(("insert", table, key, row))

    def register_dirty(self, table: str, key: str, row: dict[str, object]) -> None:
        self._ops.append(("update", table, key, row))

    def register_deleted(self, table: str, key: str) -> None:
        self._ops.append(("delete", table, key, None))

    def commit(self) -> None:
        self._db.apply(self._ops)
        self._ops.clear()
        self.committed = True

    def rollback(self) -> None:
        self._ops.clear()

    def __enter__(self) -> UnitOfWork:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        if exc_type is None:
            self.commit()
        else:
            self.rollback()


def transfer(db: Database, src: str, dst: str, amount: int) -> None:
    accounts = db.tables["accounts"]
    with UnitOfWork(db) as uow:
        src_balance = int(str(accounts[src]["balance"])) - amount
        uow.register_dirty("accounts", src, {"balance": src_balance})
        uow.register_dirty(
            "accounts", dst, {"balance": int(str(accounts[dst]["balance"])) + amount}
        )
        uow.register_new("ledger", f"{src}->{dst}", {"amount": amount})
        if src_balance < 0:
            raise ValueError("insufficient funds")


def demo() -> list[str]:
    db = Database()
    with UnitOfWork(db) as uow:
        uow.register_new("accounts", "A", {"balance": 100})
        uow.register_new("accounts", "B", {"balance": 20})
    transfer(db, "A", "B", 30)
    lines = [f"after transfer: {db.tables['accounts']} (commits={db.commits})"]
    try:
        transfer(db, "B", "A", 500)
    except ValueError as exc:
        lines.append(f"failed transfer rolled back ({exc}): {db.tables['accounts']}")
    lines.append(f"ledger: {list(db.tables['ledger'])}, commits={db.commits}")
    return lines
