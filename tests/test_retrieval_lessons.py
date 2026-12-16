import unittest

from lab import retrieval_lessons as examples


class Lessons(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(examples.LESSONS["normalize"](), ["ledger", "transfer"])

    def test_windows(self):
        self.assertEqual(examples.LESSONS["windows"](),
                         ["retry circuit breaker", "circuit breaker recovery"])

    def test_postings(self):
        self.assertEqual(examples.LESSONS["postings"]()["transfer"], ["ledger"])
        self.assertEqual(examples.postings("b")["transfer"], ["private"])

    def test_bm25(self):
        self.assertEqual(examples.LESSONS["bm25"](), ["retry"])
        self.assertEqual(examples.lexical("unmatched"), [])

    def test_representation(self):
        x, y, z = examples.LESSONS["representation"]()
        self.assertAlmostEqual(x*x + y*y, 1)
        self.assertEqual(z, 0)
        self.assertEqual(examples.encode(""), (0, 0, 0))

    def test_exact(self):
        self.assertEqual(examples.lexical("payment"), [])
        self.assertEqual(examples.LESSONS["exact"](), ["ledger"])
        self.assertEqual(examples.nearest("payment", "b"), ["private"])

    def test_ann(self):
        self.assertEqual(examples.LESSONS["ann"](),
                         dict(exact=["ledger", "retry"], candidates=["ledger"], recall=.5))

    def test_towers(self):
        self.assertEqual(examples.LESSONS["towers"](), ["retry", "trace"])
        self.assertEqual(examples.personalized(["private"]), [])
