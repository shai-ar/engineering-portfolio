import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("history", Path(__file__).with_name("history.py"))
history = importlib.util.module_from_spec(spec)
spec.loader.exec_module(history)

class HistoryTest(unittest.TestCase):
    def test_baseline_and_delta(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            snapshots = root / "snapshots"
            snapshots.mkdir()
            for day, stars in [("2026-01-01", 2), ("2026-01-03", 5)]:
                (snapshots / (day + ".json")).write_text(json.dumps({
                    "schema_version": 1, "collected_at": day + "T00:00:00Z",
                    "repositories": [{"repository": "example", "stars": stars, "forks": 0}]}))
            history.build(snapshots, root / "out")
            report = (root / "out/history.md").read_text()
            self.assertIn("example | 2026-01-03 | 2026-01-01 | 5 | 3 | 0 | 0", report)
            self.assertIn("Unavailable", report)

if __name__ == "__main__":
    unittest.main()
