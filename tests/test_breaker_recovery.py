import unittest
from lab.resilience import Breaker

class BreakerRecoveryTests(unittest.TestCase):
    def test_open_cooldown_recovery(self):
        now = [0]
        calls = []
        breaker = Breaker(2, 5, lambda: now[0])
        def fail():
            calls.append(1)
            raise OSError('synthetic failure')
        for _ in range(2):
            with self.assertRaises(OSError):
                breaker.call(fail)
        with self.assertRaisesRegex(RuntimeError, 'circuit open'):
            breaker.call(fail)
        self.assertEqual(len(calls), 2)
        now[0] = 5
        self.assertEqual(breaker.call(lambda: 42), 42)
        self.assertEqual(breaker.failures, 0)
        self.assertIsNone(breaker.opened)
