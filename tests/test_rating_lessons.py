"""Reconcile synthetic usage windows with progressive integer tariffs."""
import unittest
from lab.rating import Tier, rate


class Rating(unittest.TestCase):
    def charge(self, usage):
        return rate(usage, [Tier(3, 10), Tier(5, 6)], 2)

    def test_marginal_price(self):
        cumulative = [self.charge(i) for i in range(8)]
        self.assertEqual([b-a for a, b in zip(cumulative, cumulative[1:])],
                         [10, 10, 10, 6, 6, 2, 2])
        with self.assertRaises(ValueError):
            self.charge(True)

    def test_window_reset(self):
        windows = [2, 2, 3]
        self.assertEqual(sum(map(self.charge, windows)), 70)
        self.assertEqual(self.charge(sum(windows)), 46)
        with self.assertRaises(ValueError):
            self.charge(0.5)

    def test_late_correction(self):
        original = self.charge(7)
        revision = self.charge(4) - original
        self.assertEqual(revision, -10)
        self.assertEqual(original + revision, self.charge(4))
        self.assertNotEqual(revision, -self.charge(3))
        with self.assertRaises(ValueError):
            self.charge(-1)

    def test_tariff_migration(self):
        # A new flat price favors small accounts but can raise large bills.
        deltas = [rate(i, [], 7) - self.charge(i) for i in range(10)]
        self.assertEqual([i for i, delta in enumerate(deltas) if delta > 0], [7, 8, 9])
        with self.assertRaises(ValueError):
            rate(1, [], -1)
