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
