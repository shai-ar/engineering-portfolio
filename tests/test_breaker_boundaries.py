import unittest
from lab.resilience import Breaker

class BreakerBoundaryTests(unittest.TestCase):
    def test_failed_probe_restarts_cooldown(self):
        now = 0
        calls = []
        breaker = Breaker(1, 3, lambda: now)
        def fail():
            calls.append(now)
            raise OSError("outage")
        with self.assertRaises(OSError):
            breaker.call(fail)
        now = 2
        with self.assertRaisesRegex(RuntimeError, "circuit open"):
            breaker.call(fail)
        now = 3
        with self.assertRaises(OSError):
            breaker.call(fail)
        now = 5
        with self.assertRaisesRegex(RuntimeError, "circuit open"):
            breaker.call(fail)
        now = 6
        self.assertEqual(breaker.call(lambda: "recovered"), "recovered")
        self.assertEqual(calls, [0, 3])
        self.assertEqual(breaker.failures, 0)
        self.assertIsNone(breaker.opened)

    def test_probe_timeline(self):
        from lab.breaker_probe import run

        outcomes = [
            "backend_failure", "rejected", "rejected", "backend_failure",
            "rejected", "rejected", "success", "success",
        ]
        self.assertEqual(run(), [
            {"tick": tick, "outcome": outcome}
            for tick, outcome in enumerate(outcomes)
        ])
