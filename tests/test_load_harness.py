import unittest
from lab.load_harness import run

class LoadTests(unittest.TestCase):
    def test_concurrent(self):
        r = run(40, 4)
        self.assertEqual((r['accepted'], r['duplicates'], r['entries']), (40,40,80))
        self.assertEqual(r['balances'], [-40,40])
        self.assertLessEqual(r['p50_ms'], r['p95_ms'])
        self.assertLessEqual(r['p95_ms'], r['p99_ms'])
        self.assertGreater(r['operations_per_second'], 0)
    def test_bounds(self):
        for args in [(0,1),(10001,1),(1,17),(True,1)]:
            with self.assertRaises(ValueError):
                run(*args)
