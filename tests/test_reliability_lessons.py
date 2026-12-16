"""Small deterministic availability and latency experiments."""
import unittest
from lab.distributed_examples import Cluster, error_budget, latency_model, retry


class Reliability(unittest.TestCase):
    def test_partition(self):
        cluster = Cluster()
        self.assertTrue(cluster.write(0, 12, [0, 1]))
        self.assertFalse(cluster.write(2, 20, [2]))
        self.assertTrue(cluster.write(2, 20, [2], policy="AP"))
        self.assertEqual(cluster.read(0, [0, 1]), 12)
        cluster.heal()
        self.assertEqual([cluster.read(i, [i], "AP") for i in range(3)], [20]*3)

    def test_quorum_latency(self):
        samples = [[2, 4, 8], [2, 4, 800], [2, 400, 800]]
        self.assertEqual([latency_model(row, 2) for row in samples], [4, 4, 400])
        self.assertEqual([latency_model(row, 3) for row in samples], [8, 800, 800])
        with self.assertRaises(ValueError):
            latency_model([1, 2], 3)

    def test_backoff(self):
        waits = []
        self.assertEqual(retry(lambda: 42, 1, waits.append), 42)

        def timeout():
            raise TimeoutError("synthetic outage")

        with self.assertRaises(TimeoutError):
            retry(timeout, attempts=6, sleep=waits.append, jitter=lambda: .25)
        self.assertEqual(waits, [1.25, 2.25, 4.25, 8.25, 8.25])
        self.assertGreater(sum(waits), 20)
        with self.assertRaises(ValueError):
            retry(timeout, 0, waits.append)

    def test_error_budget(self):
        # Equal failure counts can represent different failure rates.
        windows = [(100, 5), (9900, 5)]
        remaining = sum(error_budget(n, failed, .999) for n, failed in windows)
        self.assertAlmostEqual(remaining, 0)
        self.assertAlmostEqual(remaining, error_budget(10000, 10, .999))
        self.assertLess(error_budget(10000, 11, .999), 0)
        with self.assertRaises(ValueError):
            error_budget(2, 3, .99)
