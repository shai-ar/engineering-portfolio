"""Reproduce SQLite visibility and recovery without sleeps or network services."""
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest


class Persistence(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "inventory.sqlite"
        self.writer = sqlite3.connect(path, isolation_level=None, timeout=0)
        self.addCleanup(self.writer.close)
        self.assertEqual(self.writer.execute("PRAGMA journal_mode=WAL").fetchone()[0], "wal")
        self.writer.executescript("""
            CREATE TABLE stock (sku TEXT PRIMARY KEY, qty INTEGER CHECK(qty >= 0),
                                version INTEGER DEFAULT 0);
            INSERT INTO stock(sku, qty) VALUES ('red', 5), ('blue', 2);
        """)
        self.reader = sqlite3.connect(path, isolation_level=None, timeout=0)
        self.addCleanup(self.reader.close)

    def quantity(self):
        return self.reader.execute("SELECT qty FROM stock WHERE sku='red'").fetchone()[0]

    def test_snapshot(self):
        self.reader.execute("BEGIN")
        self.assertEqual(self.quantity(), 5)
        self.writer.execute("UPDATE stock SET qty=4 WHERE sku='red'")
        self.assertEqual(self.quantity(), 5)
        with self.assertRaises(sqlite3.OperationalError) as error:
            self.reader.execute("UPDATE stock SET qty=3 WHERE sku='red'")
        self.assertEqual(error.exception.sqlite_errorcode, sqlite3.SQLITE_BUSY_SNAPSHOT)
        self.reader.commit()
        self.assertEqual(self.quantity(), 4)

    def test_writer_admission(self):
        self.writer.execute("BEGIN IMMEDIATE")
        with self.assertRaises(sqlite3.OperationalError) as error:
            self.reader.execute("BEGIN IMMEDIATE")
        self.assertEqual(error.exception.sqlite_errorcode, sqlite3.SQLITE_BUSY)
        self.writer.rollback()
        self.reader.execute("BEGIN IMMEDIATE")
        self.assertTrue(self.reader.in_transaction)
        self.reader.rollback()

    def test_compare_and_swap(self):
        update = """UPDATE stock SET qty=qty-1, version=version+1
                    WHERE sku='red' AND version=? AND qty>0"""
        observed = self.reader.execute("SELECT version FROM stock WHERE sku='red'").fetchone()
        self.assertEqual(self.writer.execute(update, observed).rowcount, 1)
        self.assertEqual(self.reader.execute(update, observed).rowcount, 0)
        self.assertEqual(self.quantity(), 4)

    def test_savepoint(self):
        self.writer.execute("BEGIN")
        self.writer.execute("UPDATE stock SET qty=qty-1 WHERE sku='red'")
        self.writer.execute("SAVEPOINT optional_bundle")
        self.writer.execute("UPDATE stock SET qty=qty-1 WHERE sku='red'")
        with self.assertRaises(sqlite3.IntegrityError):
            self.writer.execute("UPDATE stock SET qty=qty-3 WHERE sku='blue'")
        self.writer.execute("ROLLBACK TO optional_bundle")
        self.writer.execute("RELEASE optional_bundle")
        self.assertEqual(self.quantity(), 5)
        self.writer.commit()
        self.assertEqual(self.quantity(), 4)
        self.assertEqual(self.reader.execute("SELECT sum(qty) FROM stock").fetchone()[0], 6)
