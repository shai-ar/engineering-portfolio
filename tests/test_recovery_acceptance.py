import unittest
from lab.resilience import Breaker

class RecoveryAcceptance(unittest.TestCase):
    def test_failed_probe_renews_cooldown(self):
        now = [0]
        calls = []
        breaker = Breaker(2, 5, lambda: now[0])
        def fail():
            calls.append(now[0])
            raise OSError('synthetic outage')
        for _ in range(2):
            with self.assertRaises(OSError):
                breaker.call(fail)
        now[0] = 4
        with self.assertRaisesRegex(RuntimeError, 'circuit open'):
            breaker.call(fail)
        now[0] = 5
        with self.assertRaises(OSError):
            breaker.call(fail)
        now[0] = 9
        with self.assertRaisesRegex(RuntimeError, 'circuit open'):
            breaker.call(fail)
        self.assertEqual(calls, [0, 0, 5])
        now[0] = 10
        self.assertEqual(breaker.call(lambda: 'ok'), 'ok')
        self.assertEqual(breaker.failures, 0)
        self.assertIsNone(breaker.opened)

    def test_invalid_policy(self):
        for threshold, cooldown in [(0, 5), (1, 0), (1, -1)]:
            with self.assertRaises(ValueError):
                Breaker(threshold, cooldown, lambda: 0)

    def test_invalid_policy_types_and_nonfinite_values(self):
        for threshold, cooldown in [(True, 1), (1.5, 1), (float("nan"), 1),
                                    (1, True), (1, float("nan")), (1, float("inf")),
                                    (1, "1"), (1, None)]:
            with self.subTest(threshold=threshold, cooldown=cooldown):
                with self.assertRaises(ValueError):
                    Breaker(threshold, cooldown, lambda: 0)
        with self.assertRaises(ValueError):
            Breaker(1, 0.5, None)
        self.assertEqual(Breaker(1, 0.5, lambda: 0).call(lambda: 42), 42)
