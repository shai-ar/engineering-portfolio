from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from lessons.workshop.modules import load_modules


class ModuleTests(unittest.TestCase):
    def test_commands_and_index(self):
        modules = load_modules()
        self.assertEqual(list(modules), [f"M{i:02}" for i in range(1, 13)])
        index = Path("lessons/013-engineering-workshop/README.md").read_text()
        command = [sys.executable, "-m", "lessons.workshop"]
        listing = subprocess.check_output(command + ["modules"], text=True)
        for code, module in modules.items():
            with self.subTest(code=code):
                self.assertIn(module.label, listing)
                self.assertIn(module.table_row, index.splitlines())
                result = subprocess.run(command + [code], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f"Ran {len(module.ids)} tests", result.stderr)
        self.assertEqual(subprocess.run(command + ["M99"], capture_output=True).returncode, 2)

    def test_invalid_assignments(self):
        valid = "M01 · Example\t2\t001-002\n"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "core.tsv"
            for row in ("M01 · Other\t1\t003-003", "M02 · Other\t1\t002-002",
                        "M2 · Other\t1\t003-003", "M02 · Other\t2\t003-003",
                        "M02 · Other\t1\t004-003", "M02 · Other\t2\t003-003 003-003"):
                with self.subTest(row=row), self.assertRaises(ValueError):
                    path.write_text(valid + row)
                    load_modules(path)
