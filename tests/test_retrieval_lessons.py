import unittest

from lab import retrieval_lessons as examples


class Lessons(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(examples.LESSONS["normalize"](), ["ledger", "transfer"])

        self.assertEqual(examples.tokens("CAFE\u0301"), ["café"])
        self.assertEqual(examples.tokens("..."), [])
        with self.assertRaises(ValueError):
            examples.tokens(None)

    def test_windows(self):
        self.assertEqual(examples.LESSONS["windows"](),
                         ["retry circuit breaker", "circuit breaker recovery"])

        with self.assertRaisesRegex(ValueError, "output budget"):
            examples.chunks(("x"*50 + " ")*400, 200, 199)
        with self.assertRaises(ValueError):
            examples.chunks("a b", 2, 2)
        self.assertEqual(examples.chunks("one two", 2, 1), ["one two"])
        self.assertEqual(examples.chunks("a"*100_000), ["a"*100_000])
        with self.assertRaises(ValueError):
            examples.chunks("a"*100_001)

    def test_postings(self):
        self.assertEqual(examples.LESSONS["postings"]()["transfer"], ["ledger"])
        self.assertEqual(examples.postings("b")["transfer"], ["private"])

        self.assertEqual(examples.postings("absent"), {})
        with self.assertRaisesRegex(ValueError, "tenant"):
            examples.postings("  ")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            examples.postings("a", [("a","d","one"), ("a","d","two")])
        self.assertEqual(examples.postings("a", [("a","d","one one"),
                                                ("b","d","two")]), {"one": ["d"]})

    def test_bm25(self):
        self.assertEqual(examples.LESSONS["bm25"](), ["retry"])
        self.assertEqual(examples.lexical("unmatched"), [])

        docs = [("a","z","term"), ("a","a","term"), ("b","x","term")]
        self.assertEqual(examples.search(docs,"a","term",1)[0][0], "a")
        for limit in (True, 0, 101):
            with self.assertRaises(ValueError):
                examples.lexical("term", k=limit)

    def test_representation(self):
        x, y, z = examples.LESSONS["representation"]()
        self.assertAlmostEqual(x*x + y*y, 1)
        self.assertEqual(z, 0)
        self.assertEqual(examples.encode(""), (0, 0, 0))

        self.assertEqual(examples.encode("outage outage"), (0, 1, 0))
        self.assertEqual(examples.encode("unknown"), (0, 0, 0))
        with self.assertRaises(ValueError):
            examples.encode(42)

    def test_exact(self):
        self.assertEqual(examples.lexical("payment"), [])
        self.assertEqual(examples.LESSONS["exact"](), ["ledger"])
        self.assertEqual(examples.nearest("payment", "b"), ["private"])
        self.assertEqual(examples.nearest("unrelated"), [])

    def test_ann(self):
        self.assertEqual(examples.LESSONS["ann"](),
                         dict(exact=["ledger", "retry"], candidates=["ledger"], recall=.5))
        self.assertEqual(examples.nearest("unrelated", approximate=True), [])

    def test_towers(self):
        self.assertEqual(examples.LESSONS["towers"](), ["retry", "trace"])
        self.assertEqual(examples.personalized(["private"]), [])
        with self.assertRaises(ValueError):
            examples.personalized("retry")

    def test_expansion(self):
        self.assertEqual(examples.lexical("outage"), [])
        self.assertEqual(examples.LESSONS["expansion"](), ["retry"])
        self.assertEqual(examples.expand("payment", tenant="b"), ["private"])
        self.assertEqual(examples.expand("unknown"), [])

    def test_fusion(self):
        self.assertEqual(examples.LESSONS["fusion"](), ["trace", "ledger"])
        self.assertEqual(examples.hybrid("trace payment", "b"), ["private"])
        with self.assertRaises(ValueError):
            examples.fuse([["ledger", "ledger"]])

    def test_rerank(self):
        self.assertEqual(examples.LESSONS["rerank"](), ["retry"])
        self.assertEqual(examples.rerank("absent"), [])
        self.assertEqual(examples.promote("circuit breaker", ["ledger", "retry"],
                                          examples.corpus("a")), ["retry", "ledger"])

    def test_diversity(self):
        result = examples.LESSONS["diversity"]()
        self.assertEqual(result["windows"].count("retry"), 2)
        self.assertCountEqual(result["parents"], ["retry", "trace"])
        self.assertEqual(examples.diversify("unknown"), {"windows": [], "parents": []})

    def test_metrics(self):
        first, second = examples.LESSONS["metrics"]()
        self.assertEqual(first["recall"], second["recall"])
        self.assertEqual(second["mrr"], .5)
        self.assertLess(second["ndcg"], first["ndcg"])
        with self.assertRaises(ValueError):
            examples.evaluate(["ledger", "ledger"], {"ledger"})

    def test_benchmark(self):
        report = examples.LESSONS["benchmark"]()
        self.assertEqual(len(report["queries"]), 4)
        self.assertEqual(report["macro"]["recall"], .75)
        self.assertEqual(report["queries"][-1]["ranked"], [])
        with self.assertRaises(ValueError):
            examples.benchmark(0)

    def test_isolation(self):
        self.assertEqual(examples.LESSONS["isolation"](),
                         {"a": ["ledger"], "b": ["private"]})
        for tenant in ("", "unknown", None, []):
            with self.assertRaises(ValueError):
                examples.serve(tenant, "payment")

    def test_serving(self):
        self.assertEqual(examples.LESSONS["serving"](), ["trace"])
        for query, limit in [(" ", 1), ("x"*257, 1), ("x", True), ("x", 4)]:
            with self.assertRaises(ValueError):
                examples.serve("a", query, limit)

    def test_independent_commands(self):
        import json
        import subprocess
        import sys

        self.assertEqual(len(examples.LESSONS), 16)
        for name, run in examples.LESSONS.items():
            with self.subTest(name=name):
                output = subprocess.check_output(
                    [sys.executable, "-m", "lab.retrieval_lessons", name],
                    timeout=10, text=True)
                self.assertEqual(json.loads(output), {name: json.loads(json.dumps(run()))})
