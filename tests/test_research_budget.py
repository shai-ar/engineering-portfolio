"""Run the product examples against the public decision interface."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile
from threading import Barrier
import unittest

from lab.research_budget import Budget

ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / "lessons/004-spec-driven-delivery/spec.json").read_text())


class BudgetAcceptance(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "budget.db"

    def test_examples(self):
        self.assertEqual(SPEC["version"], 1)
        self.assertEqual([s["id"] for s in SPEC["scenarios"]], ["BUD-01", "BUD-02", "BUD-03"])
        for scenario in SPEC["scenarios"]:
            budget = Budget(self.path, scenario["id"], scenario["budget"])
            self.assertTrue(scenario["steps"])
            for step in scenario["steps"]:
                with self.subTest(rule=scenario["id"], query=step["query"]):
                    self.assertEqual(budget.request(step["query"], step["cost"]), step["decision"])
                    self.assertEqual(budget.remaining(), step["remaining"])

    def test_parallel_children(self):
        race = SPEC["race"]
        self.assertEqual(race["id"], "BUD-04")
        budget = Budget(self.path, "parent", race["budget"])
        ready = Barrier(race["workers"], timeout=10)

        def child(i):
            ready.wait()
            return budget.request(f"query-{i}", race["cost"])

        with ThreadPoolExecutor(max_workers=race["workers"]) as pool:
            outcomes = list(pool.map(child, range(race["workers"])))
        self.assertCountEqual(outcomes, ["granted"] * race["granted"]
                              + ["exhausted"] * (race["workers"] - race["granted"]))
        self.assertEqual(budget.remaining(), race["remaining"])
        self.assertEqual(budget.remaining() + outcomes.count("granted") * race["cost"],
                         race["budget"])

    def test_reopen_and_parent_isolation(self):
        self.assertEqual(Budget(self.path, "a", 5).request("x", 3), "granted")
        reopened = Budget(self.path, "a", 5)
        self.assertEqual(reopened.request("x", 3), "duplicate")
        self.assertEqual(Budget(self.path, "b", 5).request("x", 3), "granted")
        with self.assertRaises(ValueError):
            Budget(self.path, "a", 10)
        self.assertEqual(reopened.remaining(), 2)

    def test_invalid_requests(self):
        budget = Budget(self.path, "a", 5)
        for value in (True, 0, -1, 2**63, 1.5, "1"):
            with self.assertRaises(ValueError):
                budget.request("q", value)
        with self.assertRaises(ValueError):
            budget.request(" ", 1)
        self.assertEqual(budget.remaining(), 5)

    def test_failed_grant_rolls_back_debit(self):
        import sqlite3
        from contextlib import closing
        budget = Budget(self.path, "a", 5)
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("""CREATE TRIGGER fail_grant BEFORE INSERT ON grants
                          BEGIN SELECT RAISE(ABORT, 'fixture failure'); END""")
            with self.assertRaises(sqlite3.IntegrityError):
                budget.request("q", 2)
            self.assertEqual(budget.remaining(), 5)
            db.execute("DROP TRIGGER fail_grant")
        self.assertEqual(budget.request("q", 2), "granted")

    def test_concurrent_replay(self):
        budget = Budget(self.path, "a", 10)
        with ThreadPoolExecutor(max_workers=8) as pool:
            outcomes = list(pool.map(lambda _: budget.request("same", 3), range(8)))
        self.assertCountEqual(outcomes, ["granted"] + ["duplicate"] * 7)
        self.assertEqual(budget.remaining(), 7)

    def test_policy_rollout_and_rollback(self):
        change = json.loads((ROOT / "lessons/004-spec-driven-delivery/change-001.json").read_text())
        self.assertEqual((change["id"], change["version"], change["cap"]), ("BUD-05", 2, 4))
        self.assertEqual([step["policy"] for step in change["steps"]], [1, 2, 2, 2, 1, 1])
        for step in change["steps"]:
            ledger = Budget(self.path, "canary", change["budget"], policy=step["policy"])
            with self.subTest(policy=step["policy"], query=step["query"]):
                decision = ledger.request(step["query"], step["cost"])
                self.assertEqual(decision, step["decision"])
                self.assertEqual(ledger.remaining(), step["remaining"])

    def test_unknown_policy_cannot_fall_back(self):
        for policy in (True, 3, "2", None):
            with self.assertRaises(ValueError):
                Budget(self.path, "canary", 12, policy=policy)
