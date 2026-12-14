import unittest
from lab.retrieval_benchmark import benchmark

class RetrievalBenchmarkTests(unittest.TestCase):
    def test_fixture(self):
        result = benchmark()
        self.assertEqual(result["macro"], {"recall": .75, "mrr": .75, "ndcg": .75})
        self.assertEqual([row["ranked"] for row in result["queries"]],
                         [["ledger"], ["retry"], ["trace"], []])

    def test_bounds(self):
        for k in (0, 101):
            with self.assertRaises(ValueError):
                benchmark(k)
