"""SQLite-backed, single-currency double-entry transfer prototype."""
import sqlite3

class Ledger:
    def __init__(self, path):
        self.db = sqlite3.connect(path, isolation_level=None, timeout=5)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS transfers (
            id TEXT PRIMARY KEY, debit TEXT NOT NULL, credit TEXT NOT NULL,
            amount INTEGER NOT NULL CHECK(amount > 0), CHECK(debit <> credit)
        );
        CREATE TABLE IF NOT EXISTS entries (
            transfer_id TEXT REFERENCES transfers(id), account TEXT NOT NULL,
            amount INTEGER NOT NULL, PRIMARY KEY(transfer_id, account)
        );
        """)
    def transfer(self, key, debit, credit, amount):
        if not all(isinstance(s, str) and 0 < len(s) <= 128 for s in (key,debit,credit)):
            raise ValueError("invalid identifiers")
        if debit == credit or type(amount) is not int or not 0 < amount <= 10**12:
            raise ValueError("invalid transfer")
        self.db.execute("BEGIN IMMEDIATE")
        try:
            existing = self.db.execute("SELECT debit,credit,amount FROM transfers WHERE id=?", (key,)).fetchone()
            if existing is not None:
                if existing != (debit, credit, amount):
                    raise ValueError("idempotency conflict")
                self.db.commit()
                return False
            self.db.execute("INSERT INTO transfers VALUES (?,?,?,?)", (key,debit,credit,amount))
            self.db.executemany("INSERT INTO entries VALUES (?,?,?)", [(key,debit,-amount),(key,credit,amount)])
            self.db.commit()
            return True
        except BaseException:
            self.db.rollback()
            raise
    def balance(self, account):
        return self.db.execute("SELECT COALESCE(SUM(amount),0) FROM entries WHERE account=?", (account,)).fetchone()[0]
    def close(self):
        self.db.close()
