import unittest
from lab.retrieval_primitives import chunks, fuse


class RetrievalPrimitivesTests(unittest.TestCase):
    def test_chunk_overlap(self):
        self.assertEqual(chunks("a b c d e", 3, 1), ["a b c", "c d e"])
        self.assertEqual(chunks("", 3, 1), [])
        self.assertEqual(chunks("a b c", 3, 1), ["a b c"])

    def test_chunk_rejects_invalid_budget(self):
        with self.assertRaises(ValueError):
            chunks("a", 3, 3)
        with self.assertRaises(ValueError):
            chunks("a " * 10001)

    def test_fusion_rewards_agreement(self):
        self.assertEqual(fuse([["a", "b"], ["c", "b"]]), ["b", "a", "c"])
        self.assertEqual(fuse([]), [])

    def test_fusion_rejects_duplicates_and_bounds(self):
        for rankings in ([["a", "a"]], [[""]] , [["a"]] * 17):
            with self.assertRaises(ValueError):
                fuse(rankings)
