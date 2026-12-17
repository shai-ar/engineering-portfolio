"""Keep generated review views and the independent replay aligned with P004."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from scripts.check_budget_parity import check
from scripts.export_sdd import export, render
from scripts.verify_research_spec import GUIDE


class ViewTests(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads((GUIDE / "requirements.json").read_text())
        self.tasks = json.loads((GUIDE / "tasks.json").read_text())

    def test_requirements_and_tasks_are_present_in_every_view(self):
        views = render(self.spec, self.tasks)
        for root in ("openspec", "spec-kit", "myspec", ".kiro"):
            files = {path: body for path, body in views.items() if path.startswith(root + "/")}
            requirements, = [v for k, v in files.items() if k.endswith(("/spec.md", "/requirements.md"))]
            tasks, = [v for k, v in files.items() if k.endswith("/tasks.md")]
            for rule in self.spec["requirements"]:
                self.assertIn(rule["id"], requirements)
                self.assertIn(rule["shall"], requirements)
                for raw, _, decision, debit in rule["examples"]:
                    self.assertIn(raw, requirements)
                    self.assertIn(f"return `{decision}` and debit {debit}", requirements)
            for task in self.tasks:
                self.assertIn(task["test"], tasks)
                self.assertIn(task["id"], tasks)

    def test_open_spec_preserves_replay_preconditions(self):
        files = render(self.spec, self.tasks)
        text = files["openspec/changes/add-research-proposals/specs/research-proposals/spec.md"]
        self.assertEqual(text.count("#### Scenario:"), 15)
        replay = text.split("#### Scenario: REQ-05 example 2")[1].split("### Requirement:")[0]
        self.assertIn('Previous steps in order: the scheduler receives `{"query":"index"}` with search permission', replay)
        self.assertIn("return `duplicate` and debit 0", replay)

    def test_export_is_repeatable_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            one, two = Path(tmp) / "one", Path(tmp) / "two"
            self.assertEqual(export(one), 16)
            page = (one / "review.html").read_text()
            self.assertEqual(page.count("<details "), 6)
            self.assertIn("15 checked decisions", page)
            self.assertNotIn('{"query":', page)
            self.assertIn("<td>duplicate</td><td>3</td>", page)
            export(two)
            with self.assertRaises(FileExistsError):
                export(one)
            for path in one.rglob("*"):
                if not path.is_file():
                    continue
                self.assertEqual(path.read_bytes(), (two / path.relative_to(one)).read_bytes())


@unittest.skipUnless(shutil.which("node"), "optional Node.js reference")
class ParityTests(unittest.TestCase):
    def test_rollout_matches_and_mutation_fails(self):
        change = json.loads((GUIDE / "change-001.json").read_text())
        self.assertEqual(len(check(change)), 6)
        change["cap"] = 5
        with self.assertRaisesRegex(ValueError, "BUD-05 step 3"):
            check(change)
