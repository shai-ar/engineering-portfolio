import unittest
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from lab.resilience import Breaker


class ConcurrentBreakerTests(unittest.TestCase):
    def test_single_probe(self):
        now = [0]
        breaker = Breaker(1, 3, lambda: now[0])
        def fail():
            raise ValueError("outage")
        with self.assertRaises(ValueError):
            breaker.call(fail)
        now[0] = 3
        entered, release = Event(), Event()
        def probe():
            entered.set()
            if not release.wait(5):
                raise TimeoutError("probe release")
            return 42
        with ThreadPoolExecutor(max_workers=2) as pool:
            future = pool.submit(breaker.call, probe)
            try:
                self.assertTrue(entered.wait(5))
                with self.assertRaisesRegex(RuntimeError, "circuit open"):
                    breaker.call(lambda: self.fail("second probe admitted"))
            finally:
                release.set()
            self.assertEqual(future.result(timeout=5), 42)
        self.assertEqual(breaker.call(lambda: 7), 7)

    def test_stale_success_does_not_close_open_circuit(self):
        breaker = Breaker(1, 3, lambda: 0)
        entered, release = Event(), Event()
        def slow():
            entered.set()
            if not release.wait(5):
                raise TimeoutError("release")
        def fail():
            raise ValueError("outage")
        with ThreadPoolExecutor(max_workers=2) as pool:
            future = pool.submit(breaker.call, slow)
            try:
                self.assertTrue(entered.wait(5))
                with self.assertRaises(ValueError):
                    breaker.call(fail)
            finally:
                release.set()
            future.result(timeout=5)
        with self.assertRaisesRegex(RuntimeError, "circuit open"):
            breaker.call(lambda: None)


    def test_failed_probe_renews_cooldown(self):
        now = [0]
        breaker = Breaker(1, 3, lambda: now[0])

        def fail():
            raise ValueError("outage")

        with self.assertRaises(ValueError):
            breaker.call(fail)
        now[0] = 3
        with self.assertRaises(ValueError):
            breaker.call(fail)
        now[0] = 5
        with self.assertRaisesRegex(RuntimeError, "circuit open"):
            breaker.call(lambda: self.fail("premature probe"))
        now[0] = 6
        self.assertEqual(breaker.call(lambda: 42), 42)

    def test_interrupted_probe_releases_admission(self):
        now = [0]
        breaker = Breaker(1, 3, lambda: now[0])

        def fail():
            raise ValueError("outage")

        def interrupt():
            raise KeyboardInterrupt()

        with self.assertRaises(ValueError):
            breaker.call(fail)
        now[0] = 3
        with self.assertRaises(KeyboardInterrupt):
            breaker.call(interrupt)
        now[0] = 5
        with self.assertRaisesRegex(RuntimeError, "circuit open"):
            breaker.call(lambda: self.fail("premature probe"))
        now[0] = 6
        self.assertEqual(breaker.call(lambda: 42), 42)
