"""Check the published commands with no shared state between examples."""
from pathlib import Path
import subprocess
import sys
import unittest

from lessons.workshop.__main__ import catalog, core_tracks


ROOT = Path(__file__).resolve().parents[1]


class WorkshopTests(unittest.TestCase):
    def test_inventory(self):
        rows = list(catalog())
        self.assertEqual([row[0] for row in rows], [f"{i:03}" for i in range(1, 182)])
        self.assertEqual(len({row[1] for row in rows}), len(rows))
        self.assertEqual(len({body or target for _, _, target, body in rows}), len(rows))
        sources = {target for _, _, target, body in rows if body}
        for path in sources:
            self.assertIn(sum(row[2] == path for row in rows), range(3, 6))

    def test_core_requirements(self):
        tracks = list(core_tracks())
        self.assertEqual([quota for _, quota, _ in tracks],
                         [12, 10, 12, 12, 14, 14, 12, 12, 12, 10, 16, 14])
        self.assertEqual(len({name for name, _, _ in tracks}), 12)
        available = {number for number, *_ in catalog()}
        assigned = set()
        for subject, quota, ids in tracks:
            with self.subTest(subject=subject):
                self.assertEqual(len(ids), quota)
                self.assertEqual(len(set(ids)), quota)
                self.assertTrue(set(ids) <= available)
                self.assertFalse(assigned.intersection(ids))
                assigned.update(ids)
        self.assertEqual(len(assigned), 150)

    def test_independent_commands(self):
        for number, title, *_ in catalog():
            with self.subTest(number=number, title=title):
                run = subprocess.run(
                    [sys.executable, "-m", "lessons.workshop", number],
                    cwd=ROOT, capture_output=True, text=True, timeout=15)
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                self.assertIn("Ran 1 test", run.stderr)
                self.assertIn(title, run.stdout)

    def test_unknown_id(self):
        run = subprocess.run(
            [sys.executable, "-m", "lessons.workshop", "000"],
            cwd=ROOT, capture_output=True, text=True, timeout=15)
        self.assertEqual(run.returncode, 2)
        self.assertIn("unknown ID", run.stderr)
