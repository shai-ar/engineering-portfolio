"""Verify numbered projects, their executable transcripts and public commands."""
import doctest
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from lessons.__main__ import ROOT, example, projects


class ProjectGuides(unittest.TestCase):
    def command(self, name):
        return subprocess.run([sys.executable, "-m", "lessons", name], cwd=ROOT.parent,
                              text=True, capture_output=True, timeout=15)

    def test_published_projects(self):
        guides = projects()
        self.assertEqual(list(guides), [f"P{i:03}" for i in range(1, 14)])
        listing = self.command("list")
        self.assertEqual(listing.returncode, 0, listing.stderr)
        index = (ROOT / "README.md").read_text()
        for code, (path, label, text) in guides.items():
            with self.subTest(code=code):
                self.assertIn(f"{label}  lessons/{path.parent.name}/", listing.stdout)
                self.assertEqual(index.count(f"[{label}]({path.parent.name}/README.md)"), 1)
                self.assertIn(f"python -m lessons {code}", text)
                run = self.command(code)
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                self.assertIn(label, run.stdout)
                self.assertIn(">>> ", run.stdout)
        self.assertEqual(self.command("007").returncode, 2)

    def test_combined_examples(self):
        run = self.command("all")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("0 failed", run.stdout)

    def test_reject_inconsistent_directories(self):
        for other in ("retrieval", "002-Uppercase", "002--empty", "001-reused", "002-wrong-title"):
            with self.subTest(other=other), tempfile.TemporaryDirectory() as tmp:
                for folder in ("001-first", other):
                    path = Path(tmp, folder)
                    path.mkdir()
                    (path / "README.md").write_text("# P001 · First\n")
                with self.assertRaises(ValueError):
                    projects(Path(tmp))

    def test_old_workshop_cache_after_pull(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cache = root / "workshop" / "__pycache__"
            cache.mkdir(parents=True)
            (cache / "modules.pyc").touch()
            self.assertEqual(projects(root), {})
            (cache.parent / "README.md").touch()
            with self.assertRaisesRegex(ValueError, "NNN-topic"):
                projects(root)

    def test_missing_and_incorrect_answers(self):
        path = Path("README.md")
        for text in ("", "```pycon\n>>> x = 1\n```"):
            with self.assertRaises(ValueError):
                example(path, "Example", text)
        test = example(path, "Example", "```pycon\n>>> 2 + 2\n5\n```")
        output = []
        result = doctest.DocTestRunner().run(test, out=output.append)
        self.assertEqual(result.failed, 1)
        self.assertIn("README.md", "".join(output))
