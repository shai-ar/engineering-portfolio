"""Concurrent transfer invariants using independent SQLite connections."""
import concurrent.futures
import pathlib
import tempfile
import threading
import unittest

from lab.ledger import Ledger


class ConcurrentLedgerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = str(pathlib.Path(self.temp.name) / "ledger.db")
        ledger = Ledger(self.path)
        ledger.close()

    def race(self, requests):
        barrier = threading.Barrier(len(requests), timeout=10)

        def submit(request):
            ledger = Ledger(self.path)
            try:
                barrier.wait()
                try:
                    return "created" if ledger.transfer(*request) else "replayed"
                except ValueError as exc:
                    if str(exc) != "idempotency conflict":
                        raise
                    return "conflict"
            finally:
                ledger.close()

        with concurrent.futures.ThreadPoolExecutor(max_workers=len(requests)) as pool:
            return list(pool.map(submit, requests))

    def assert_integrity(self, count, debit, credit):
        ledger = Ledger(self.path)
        try:
            self.assertEqual(ledger.balance("a"), debit)
            self.assertEqual(ledger.balance("b"), credit)
            self.assertEqual(ledger.db.execute(
                "SELECT COUNT(*) FROM transfers").fetchone()[0], count)
            self.assertEqual(ledger.db.execute(
                "SELECT COUNT(*), COALESCE(SUM(amount),0) FROM entries"
            ).fetchone(), (2 * count, 0))
            self.assertEqual(ledger.db.execute(
                "SELECT transfer_id FROM entries GROUP BY transfer_id "
                "HAVING COUNT(*) != 2 OR SUM(amount) != 0"
            ).fetchall(), [])
        finally:
            ledger.close()

    def test_distinct_transfers(self):
        self.assertEqual(self.race([(str(i), "a", "b", 7) for i in range(8)]),
                         ["created"] * 8)
        self.assert_integrity(8, -56, 56)

    def test_identical_replays(self):
        self.assertCountEqual(self.race([("same", "a", "b", 11)] * 8),
                              ["created"] + ["replayed"] * 7)
        self.assert_integrity(1, -11, 11)

    def test_conflicting_payloads(self):
        requests = [("same", "a", "b", n) for n in (3, 5, 7, 9)]
        results = self.race(requests)
        self.assertCountEqual(results, ["created"] + ["conflict"] * 3)
        winner = requests[results.index("created")]
        self.assert_integrity(1, -winner[3], winner[3])
        ledger = Ledger(self.path)
        try:
            self.assertFalse(ledger.transfer(*winner))
            with self.assertRaisesRegex(ValueError, "idempotency conflict"):
                ledger.transfer("same", "a", "b", 99)
        finally:
            ledger.close()

    def test_rollback_after_partial_write(self):
        ledger = Ledger(self.path)
        try:
            ledger.db.execute(
                "CREATE TRIGGER reject_credit BEFORE INSERT ON entries "
                "WHEN NEW.amount > 0 BEGIN SELECT RAISE(ABORT, 'injected'); END"
            )
            import sqlite3
            with self.assertRaises(sqlite3.IntegrityError):
                ledger.transfer("retry", "a", "b", 13)
            self.assert_integrity(0, 0, 0)
            ledger.db.execute("DROP TRIGGER reject_credit")
            self.assertTrue(ledger.transfer("retry", "a", "b", 13))
        finally:
            ledger.close()
        self.assert_integrity(1, -13, 13)
