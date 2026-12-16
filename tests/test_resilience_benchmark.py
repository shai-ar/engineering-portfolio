import unittest
from lab.resilience_benchmark import compare, report

class BenchmarkTests(unittest.TestCase):
    def test_outage(self):
        r = compare()
        self.assertEqual(r["retry"]["attempts"], 22)
        self.assertEqual(r["breaker"]["attempts"], 6)
        self.assertEqual(r["retry"]["success_ticks"], [6, 7, 8, 9])
        self.assertEqual(r["breaker"]["success_ticks"], [7, 8, 9])

    def test_load(self):
        r = report()["load"]
        self.assertEqual((r["accepted"], r["duplicates"], r["entries"]), (100, 100, 200))
        self.assertEqual(r["balances"], [-100, 100])
        self.assertGreater(r["operations_per_second"], 0)
        self.assertLessEqual(r["p50_ms"], r["p95_ms"])
        self.assertLessEqual(r["p95_ms"], r["p99_ms"])
