"""Contract tests and an exhaustive small-domain check for P004."""
import itertools
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from lab.research_budget import Budget
from lab.research_proposals import propose

READ = frozenset({"search:read"})


def covers(*ids):
    def annotate(check):
        check.requirements = ids
        return check
    return annotate


class ProposalTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "parent.db"
        self.budget = Budget(self.path, "pilot", 5, policy=2)

    @covers("REQ-01")
    def test_invalid_envelope(self):
        for raw in (None, b"{}", "", "[]", "null", '{"query":0}', '{"query":" "}',
                    '{"query":"index","query":"index"}', '{"query":"index","policy":1}',
                    '{"query":"\\ud800"}', '{"query":"index"}' + " " * 1010,
                    json.dumps({"query": "q" * 129}), '{"query":"index"}{}'):
            with self.subTest(raw=repr(raw)[:40]):
                self.assertEqual(propose(raw, READ, self.budget), "invalid")
        self.assertEqual(self.budget.remaining(), 5)
        self.assertEqual(propose('{"query":"index"}'.ljust(1024), READ, self.budget), "granted")

    @covers("REQ-02", "REQ-03")
    def test_permission_precedes_lookup(self):
        # A denied result alone cannot show whether the catalog was consulted.
        with patch.object(self.budget, "request", wraps=self.budget.request) as request:
            with patch("lab.research_proposals.PRICES") as catalog:
                for scopes in (frozenset(), "search:read", None, frozenset({"other"})):
                    for name in ("index", "missing"):
                        raw = json.dumps({"query": name})
                        self.assertEqual(propose(raw, scopes, self.budget), "denied")
                self.assertEqual(catalog.mock_calls, [])
            self.assertEqual(propose('{"query":"Index"}', READ, self.budget), "unknown")
            request.assert_not_called()
        self.assertEqual(self.budget.remaining(), 5)

    @covers("REQ-04")
    def test_policy_boundary(self):
        raw = '{"query":"expand"}'
        self.assertEqual(propose(raw, READ, self.budget), "over_limit")
        self.assertEqual(propose(raw, READ, Budget(self.path, "pilot", 5)), "granted")
        self.assertEqual(propose(raw, READ, self.budget), "duplicate")
        self.assertEqual(self.budget.remaining(), 0)

    @covers("REQ-05")
    def test_replay_after_restart(self):
        self.assertEqual(propose('{"query":"index"}', READ, self.budget), "granted")
        reopened = Budget(self.path, "pilot", 5, policy=2)
        self.assertEqual(propose('{"query":"ind\\u0065x"}', READ, reopened), "duplicate")
        for left, right in itertools.product(("", " ", "\t", "\r", "\n"), repeat=2):
            with self.subTest(left=left, right=right):
                raw = '{"query"' + left + ':' + right + '"index"}'
                self.assertEqual(propose(raw, READ, reopened), "duplicate")
                self.assertEqual(reopened.remaining(), 3)
        self.assertEqual(propose('{"query":"index "}', READ, reopened), "unknown")
        self.assertEqual(reopened.remaining(), 3)

    @covers("REQ-06")
    def test_all_orders(self):
        # Independent oracle. One repeated ID, two competing three-credit grants.
        prices = {"index": 2, "review": 3, "review-extra": 3}
        orders = sorted(set(itertools.permutations(["index", "index", "review", "review-extra"])))
        self.assertEqual(len(orders), 12)
        for ceiling in range(1, 9):
            for i, order in enumerate(orders):
                budget = Budget(self.path, f"{ceiling}-{i}", ceiling, policy=2)
                granted = set()
                for name in order:
                    with self.subTest(ceiling=ceiling, order=order, query=name):
                        proposed = granted | {name}
                        if name in granted:
                            expected = "duplicate"
                        elif sum(prices[key] for key in proposed) > ceiling:
                            expected = "exhausted"
                        else:
                            expected = "granted"
                            granted = proposed
                        self.assertEqual(propose(json.dumps({"query": name}), READ, budget), expected)
                        self.assertEqual(budget.remaining() + sum(prices[k] for k in granted), ceiling)
