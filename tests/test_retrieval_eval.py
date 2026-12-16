import unittest
from math import log2
from lab.retrieval_eval import evaluate


class RetrievalEvaluationTests(unittest.TestCase):
    def test_partial_ranking(self):
        result = evaluate(['x', 'a', 'b'], {'a', 'b'}, 2)
        self.assertEqual(result['recall'], 0.5)
        self.assertEqual(result['mrr'], 0.5)
        self.assertAlmostEqual(result['ndcg'], (1 / log2(3)) / (1 + 1 / log2(3)))

    def test_perfect_and_empty(self):
        self.assertEqual(evaluate(['a'], {'a'}), dict(recall=1, mrr=1, ndcg=1))
        for ranked, truth in [([], {'a'}), (['a'], set()), (['x'], {'a'})]:
            self.assertEqual(evaluate(ranked, truth), dict(recall=0, mrr=0, ndcg=0))

    def test_invalid_inputs(self):
        for k in (0, 101, True, 1.5):
            with self.assertRaises(ValueError):
                evaluate([], [], k)
        with self.assertRaises(ValueError):
            evaluate(['a', 'a'], {'a'})

    def test_bounded_iterator(self):
        def ranking():
            yield 'a'
            raise AssertionError('consumed beyond cutoff')
        self.assertEqual(evaluate(ranking(), {'a'}, 1), dict(recall=1, mrr=1, ndcg=1))
