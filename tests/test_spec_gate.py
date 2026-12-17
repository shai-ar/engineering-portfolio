"""Mutation checks for the P004 delivery gate."""
import json
import unittest

from scripts.verify_research_spec import GUIDE, ROOT, verify


class GateTests(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads((GUIDE / "requirements.json").read_text())
        self.tasks = json.loads((GUIDE / "tasks.json").read_text())
        self.suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), "test_research_proposals.py")

    def test_repeatable_decisions(self):
        trace = verify(self.spec, self.tasks, self.suite)
        self.assertEqual(len(trace), 15)
        self.assertEqual(trace, verify(self.spec, self.tasks, self.suite))

    def test_clarification_required(self):
        self.spec["open_questions"].append("Are query IDs case sensitive?")
        with self.assertRaisesRegex(ValueError, "open questions"):
            verify(self.spec, self.tasks, self.suite)

    def test_unfinished_requirement(self):
        self.spec["requirements"][0]["shall"] = "TBD"
        with self.assertRaisesRegex(ValueError, "REQ-01 incomplete"):
            verify(self.spec, self.tasks, self.suite)

    def test_missing_example(self):
        self.spec["requirements"][0]["examples"] = []
        with self.assertRaisesRegex(ValueError, "REQ-01 missing"):
            verify(self.spec, self.tasks, self.suite)

    def test_missing_test(self):
        self.tasks[0]["test"] = "test_does_not_exist"
        with self.assertRaisesRegex(ValueError, "test inventory"):
            verify(self.spec, self.tasks, self.suite)

    def test_unmapped_requirement(self):
        self.tasks[1]["requirements"].pop()
        with self.assertRaisesRegex(ValueError, "exactly one task"):
            verify(self.spec, self.tasks, self.suite)

    def test_wrong_debit_names_the_failed_example(self):
        self.spec["requirements"][3]["examples"][0][3] = 1
        with self.assertRaisesRegex(ValueError, "REQ-04 example 1 expected granted/1, observed granted/2"):
            verify(self.spec, self.tasks, self.suite)

    def test_swapped_tests(self):
        a, b = self.tasks[:2]
        a["test"], b["test"] = b["test"], a["test"]
        with self.assertRaisesRegex(ValueError, "test coverage mismatch"):
            verify(self.spec, self.tasks, self.suite)
