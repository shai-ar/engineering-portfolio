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
