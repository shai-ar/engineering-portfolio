"""Small executable experiments with independent reference calculations."""
from itertools import accumulate
import unittest

from lab.algorithms import Fenwick, LRU, shortest_paths


class Algorithms(unittest.TestCase):
    def test_routing(self):
        # A stale entry for b remains in the heap after the detour wins.
        graph = {"a": [("b", 9), ("c", 2)], "c": [("b", 1)],
                 "b": [("d", 3)], "isolated": []}
        self.assertEqual(shortest_paths(graph, "a"), {"a": 0, "b": 3, "c": 2, "d": 6})
        graph["a"].append(("b", 1))
        self.assertEqual(shortest_paths(graph, "a")["d"], 4)
        with self.assertRaises(ValueError):
            shortest_paths({"x": [("y", -1)]}, "x")

    def test_tied_priorities(self):
        # Mixed node types cannot be compared to break a heap tie.
        edges = [(1, 0), ("one", 0)]
        for order in (edges, edges[::-1]):
            graph = {"root": order, 1: [("root", 0)], "one": [(1, 0)]}
            self.assertEqual(shortest_paths(graph, "root"), {"root": 0, 1: 0, "one": 0})
        with self.assertRaises(ValueError):
            shortest_paths({"x": [("y", float("nan"))]}, "x")

    def test_ranges(self):
        values = [0] * 6
        tree = Fenwick(len(values))
        for index, delta in [(5, 9), (0, 2), (2, 7), (2, -4)]:
            values[index] += delta
            tree.add(index, delta)
            prefix = list(accumulate(values, initial=0))
            for end in range(len(prefix)):
                for start in range(end + 1):
                    self.assertEqual(tree.prefix(end) - tree.prefix(start),
                                     prefix[end] - prefix[start])
        with self.assertRaises(IndexError):
            tree.prefix(7)

    def test_cache_pressure(self):
        def misses(capacity):
            cache = LRU(capacity)
            count = 0
            for key in "abcabcabc":
                try:
                    cache.get(key)
                except KeyError:
                    count += 1
                    cache.put(key, key)
            return count

        self.assertEqual([misses(n) for n in (1, 2, 3)], [9, 9, 3])
        with self.assertRaises(ValueError):
            misses(0)
