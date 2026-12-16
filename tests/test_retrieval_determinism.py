import json
import os
import subprocess
import sys
import unittest

from lab.retrieval import search


class RetrievalDeterminismTests(unittest.TestCase):
    def test_hash_seed_independence(self):
        script = """from lab.retrieval import search
import json
docs = [('a', '1', 'alpha beta gamma delta alpha'), ('a', '2', 'beta gamma epsilon'), ('a', '3', 'alpha delta epsilon epsilon')]
print(json.dumps(search(docs, 'a', 'alpha beta gamma delta epsilon')))
"""
        outputs = [
            subprocess.check_output(
                [sys.executable, "-c", script],
                env=dict(os.environ, PYTHONHASHSEED=str(seed)),
                text=True,
                timeout=10,
            )
            for seed in range(1, 9)
        ]
        self.assertTrue(json.loads(outputs[0]))
        self.assertEqual(len(set(outputs)), 1)

    def test_foreign_corpus_does_not_change_scores(self):
        docs = [('a', '1', 'alpha beta'), ('a', '2', 'beta')]
        expected = search(docs, 'a', 'alpha beta')
        self.assertEqual(expected, search(docs + [('b', '3', 'alpha ' * 100)], 'a', 'alpha beta'))
        self.assertEqual([], search(docs, 'missing', 'alpha'))

    def test_duplicate_identity_rejected_before_ranking(self):
        docs = [('a', 'id', 'match'), ('a', 'id', 'different')]
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            search(iter(docs), 'a', 'match', k=1)

    def test_duplicate_identity_checks_are_tenant_local(self):
        local = [('a', 'id', 'match')]
        foreign = [('b', 'id', 'match'), ('b', 'id', 'match')]
        self.assertEqual(search(local + foreign, 'a', 'match'), search(local, 'a', 'match'))
