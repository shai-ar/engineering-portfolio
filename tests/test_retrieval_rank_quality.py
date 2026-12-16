import unittest
from math import log2
from lab.retrieval_eval import evaluate

class RankQualityTests(unittest.TestCase):
    def test_partial_recall(self):
        result = evaluate(["noise", "a", "b"], {"a", "b", "c"}, 2)
        self.assertAlmostEqual(result["recall"], 1/3)
        self.assertEqual(result["mrr"], .5)
        self.assertAlmostEqual(result["ndcg"], (1/log2(3))/(1+1/log2(3)))

    def test_rank_order(self):
        self.assertGreater(evaluate(["a", "noise"], {"a"}, 2)["ndcg"],
                           evaluate(["noise", "a"], {"a"}, 2)["ndcg"])
