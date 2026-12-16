"""One durable authorization ledger per parent run, using synthetic credits."""
from contextlib import closing
from pathlib import Path
import sqlite3

MAX_CREDITS = 2**63 - 1


def _positive(value):
    if type(value) is not int or not 1 <= value <= MAX_CREDITS:
        raise ValueError("expected positive integer credits")


def _identifier(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 128:
        raise ValueError("expected a nonblank identifier up to 128 characters")


class Budget:
    """Trusted scheduler interface. Only 'granted' permits a new dispatch."""

    def __init__(self, path, parent, ceiling, *, policy=1):
        if type(policy) is not int or policy not in (1, 2):
            raise ValueError("unknown policy")
        self.policy = policy
        _identifier(parent)
        _positive(ceiling)
        self.path = Path(path)
        self.parent = parent
        with closing(self._connect()) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS budgets(
                    parent TEXT PRIMARY KEY NOT NULL,
                    ceiling INTEGER NOT NULL CHECK(ceiling > 0),
                    balance INTEGER NOT NULL CHECK(balance BETWEEN 0 AND ceiling)
                );
                CREATE TABLE IF NOT EXISTS grants(
                    parent TEXT NOT NULL REFERENCES budgets(parent),
                    query_id TEXT NOT NULL,
                    cost INTEGER NOT NULL CHECK(cost > 0),
                    PRIMARY KEY(parent, query_id)
                );
            """)
            db.execute("INSERT INTO budgets VALUES (?, ?, ?) ON CONFLICT(parent) DO NOTHING",
                       (parent, ceiling, ceiling))
            saved, = db.execute("SELECT ceiling FROM budgets WHERE parent=?", (parent,)).fetchone()
            if saved != ceiling:
                raise ValueError("parent ceiling is immutable")

    def _connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.execute("PRAGMA foreign_keys=ON")
        return db

    def remaining(self):
        with closing(self._connect()) as db:
            return db.execute("SELECT balance FROM budgets WHERE parent=?",
                              (self.parent,)).fetchone()[0]

    def request(self, query_id, cost):
        _identifier(query_id)
        _positive(cost)
        with closing(self._connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            prior = db.execute("SELECT cost FROM grants WHERE parent=? AND query_id=?",
                               (self.parent, query_id)).fetchone()
            if prior:
                return "duplicate" if prior[0] == cost else "conflict"
            if self.policy == 2 and cost > 4:
                return "over_limit"
            changed = db.execute(
                "UPDATE budgets SET balance=balance-? WHERE parent=? AND balance>=?",
                (cost, self.parent, cost))
            if changed.rowcount != 1:
                return "exhausted"
            db.execute("INSERT INTO grants VALUES (?, ?, ?)", (self.parent, query_id, cost))
            return "granted"
