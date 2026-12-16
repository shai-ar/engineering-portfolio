"""Regression cases adapted from shai-ar/api-security-engineering."""
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import unittest

from lab.api_policy import Bucket, authorize


class ApiPolicyTests(unittest.TestCase):
    def test_allowed_operations(self):
        record = {"tenant": "a", "owner": "u"}
        for action in ("read", "write"):
            self.assertTrue(authorize("a", "u", {action}, record, action))
        for tenant, subject, scopes, action in (
            ("b", "u", {"read"}, "read"),
            ("a", "v", {"read"}, "read"),
            ("a", "u", {"read"}, "write"),
            ("a", "u", {"delete"}, "delete"),
            ("a", "u", "unread", "read"),
            ("a", "u", None, "read"),
        ):
            with self.subTest(tenant=tenant, subject=subject, scopes=scopes, action=action):
                self.assertFalse(authorize(tenant, subject, scopes, record, action))

    def test_refill_and_capacity(self):
        now = [0]
        bucket = Bucket(1, 1, lambda: now[0])
        for instant, expected in [(0, True), (0, False), (0.5, False), (1, True),
                                  (0, False), (1, False), (100, True), (100, False)]:
            now[0] = instant
            self.assertEqual(bucket.allow(), expected)

    def test_invalid_inputs_preserve_balance(self):
        for value in (0, -1, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                Bucket(value, 1, lambda: 0)
            with self.assertRaises(ValueError):
                Bucket(1, value, lambda: 0)
        samples = iter([0, float("nan"), 0])
        bucket = Bucket(1, 1, lambda: next(samples))
        with self.assertRaises(ValueError):
            bucket.allow()
        self.assertTrue(bucket.allow())

    def test_shared_quota(self):
        bucket = Bucket(3, 1, lambda: 0)
        ready = Barrier(8, timeout=5)

        def admit(_):
            ready.wait()
            return bucket.allow()

        with ThreadPoolExecutor(max_workers=8) as pool:
            self.assertEqual(sum(pool.map(admit, range(8))), 3)
        self.assertFalse(bucket.allow())
