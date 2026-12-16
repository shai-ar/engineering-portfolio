"""Atomic, identity-bound, expiring approval consumption."""
import secrets
import sqlite3
import time


def _valid_fields(*values):
    return all(isinstance(value, str) and value.strip() for value in values)


class Approvals:
    def __init__(self, path, *, clock=time.time):
        self.clock = clock
        self.db = sqlite3.connect(path, isolation_level=None)
        self.db.execute("""CREATE TABLE IF NOT EXISTS approvals (
            id TEXT PRIMARY KEY, actor TEXT, tenant TEXT, tool TEXT,
            target TEXT, expires REAL)""")

    def issue(self, actor, tenant, tool, target, ttl=60):
        if (type(ttl) not in (int, float) or not 0 < ttl <= 300
                or not _valid_fields(actor, tenant, tool, target)):
            raise ValueError("invalid approval")
        key = secrets.token_urlsafe(32)
        self.db.execute("INSERT INTO approvals VALUES (?,?,?,?,?,?)",
                        (key, actor, tenant, tool, target, self.clock() + ttl))
        return key

    def consume(self, key, actor, tenant, tool, target):
        # SQLite TEXT affinity can otherwise match integer 1 to actor "1".
        if not _valid_fields(key, actor, tenant, tool, target):
            return False
        with self.db:
            # Check expiry after waiting for any concurrent writer.
            self.db.execute("BEGIN IMMEDIATE")
            result = self.db.execute(
                """DELETE FROM approvals WHERE id=? AND actor=? AND tenant=?
                   AND tool=? AND target=? AND expires>?""",
                (key, actor, tenant, tool, target, self.clock()))
            return result.rowcount == 1

    def close(self):
        self.db.close()
