"""Each case is a standalone experiment with disposable synthetic state."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest

from lab.approvals import Approvals


class ApprovalLessons(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "approvals.db"
        self.now = 10
        self.store = Approvals(self.path, clock=lambda: self.now)
        self.addCleanup(self.store.close)
        self.fields = ("1", "blue", "publish", "draft")
        self.key = self.store.issue(*self.fields, ttl=5)

    def test_identity_types(self):
        for actor in (1, True, None, [], " "):
            self.assertFalse(self.store.consume(self.key, actor, *self.fields[1:]))
        self.assertTrue(self.store.consume(self.key, *self.fields))

    def test_scope(self):
        for i in range(len(self.fields)):
            changed = list(self.fields)
            changed[i] = "other"
            self.assertFalse(self.store.consume(self.key, *changed))
        self.assertTrue(self.store.consume(self.key, *self.fields))

    def test_expiry(self):
        for ttl in (True, "5", 0, 301, float("nan")):
            with self.assertRaises(ValueError):
                self.store.issue(*self.fields, ttl=ttl)
        valid = self.store.issue(*self.fields, ttl=6)
        self.now += 5
        self.assertTrue(self.store.consume(valid, *self.fields))
        self.assertFalse(self.store.consume(self.key, *self.fields))

    def test_single_winner(self):
        gate = Barrier(4, timeout=5)

        def compete(_):
            with closing(Approvals(self.path, clock=lambda: self.now)) as store:
                gate.wait()
                return store.consume(self.key, *self.fields)

        with ThreadPoolExecutor(max_workers=4) as pool:
            self.assertCountEqual(pool.map(compete, range(4)), [True, False, False, False])
        self.assertFalse(self.store.consume(self.key, *self.fields))
