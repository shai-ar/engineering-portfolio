import tempfile
import unittest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from lab.replay import accept, ReplayConflict

class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'ledger.db'
        self.event = dict(version=2, tenantId='a', eventId='e', customerId='c', amountMinor=123, currency='EUR')

    def test_restart_and_version_equivalence(self):
        self.assertTrue(accept(self.path, self.event, tenant='a'))
        v1 = dict(self.event, version=1, amount='1.23')
        del v1['amountMinor']
        self.assertFalse(accept(self.path, v1, tenant='a'))

    def test_conflict(self):
        accept(self.path, self.event, tenant='a')
        with self.assertRaises(ReplayConflict):
            accept(self.path, dict(self.event, amountMinor=124), tenant='a')
        self.assertFalse(accept(self.path, self.event, tenant='a'))

    def test_tenant(self):
        self.assertTrue(accept(self.path, self.event, tenant='a'))
        self.assertTrue(accept(self.path, dict(self.event, tenantId='b'), tenant='b'))
        with self.assertRaises(ValueError):
            accept(self.path, self.event, tenant='b')

    def test_concurrent_duplicate(self):
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda _: accept(self.path, self.event, tenant='a'), range(32)))
        self.assertEqual(sum(results), 1)
