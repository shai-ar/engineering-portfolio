"""Offline cross-project checks. See docs/resource-allocation.md for the required checkouts."""
from contextlib import closing
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lab import findings

ALLOCATION = "https://github.com/shai-ar/enterprise-resource-allocation-architecture/tree/9d99267cafc558233692a69eaaa83b7bee50522f"
TRIAGE = "https://github.com/shai-ar/vulnerability-management/tree/10a7e8e3cf05b1d46a85fc01ce6e4df2ff134425"


def reference(directory, source, name):
    """Load only the reviewed Git blob, without importing a sibling working tree."""
    path = directory / f"{name}.py"
    project, _, revision = source.rsplit("/", 3)[1:]
    if len(revision) != 40 or any(c not in "0123456789abcdef" for c in revision):
        raise ValueError(f"Expected a full Git commit in {source}")
    repo = ROOT.parent / project
    try:
        path.write_bytes(subprocess.check_output(
            ["git", "--no-replace-objects", "-C", str(repo), "show", f"{revision}:{path.name}"]
        ))
    except subprocess.CalledProcessError as error:
        raise RuntimeError(f"Need {project} at {revision}. See docs/resource-allocation.md") from error
    spec = spec_from_file_location(f"reference_{name}", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CaseStudies(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            cls.booking = reference(path, ALLOCATION, "booking")
            cls.holds = reference(path, ALLOCATION, "holds")
            cls.assets = reference(path, TRIAGE, "findings")
            cls.sarif = reference(path, TRIAGE, "sarif_ingest")

    def test_allocation_replay_and_tenant_isolation(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "allocations.db"
            service = self.booking.Booking(path)
            with closing(sqlite3.connect(path)) as db:
                with db:
                    db.executemany("INSERT INTO inventory VALUES (?, 'capacity-pool', 1)", [("a",), ("b",)])
                for tenant in ("a", "a", "b"):
                    self.assertEqual(service.reserve(tenant, "key", "capacity-pool"), "key")
                with self.assertRaisesRegex(ValueError, "conflict"):
                    service.reserve("a", "key", "other")
                self.assertEqual(db.execute("SELECT SUM(available) FROM inventory").fetchone(), (0,))
                self.assertEqual(db.execute("SELECT COUNT(*) FROM reservations").fetchone(), (2,))

    def test_hold_replay_does_not_extend_expiry(self):
        with closing(self.holds.Holds(":memory:")) as holds:
            holds.seed("capacity-pool", 1)
            self.assertTrue(holds.hold("key", "capacity-pool", 10, 5))
            self.assertTrue(holds.hold("key", "capacity-pool", 14, 30))
            self.assertFalse(holds.hold("other", "capacity-pool", 14, 5))
            self.assertEqual(holds.expire(15), 1)
            self.assertEqual(holds.expire(15), 0)
            self.assertTrue(holds.hold("next", "capacity-pool", 15, 5))
            self.assertFalse(holds.hold("last", "capacity-pool", 15, 5))

    def test_finding_identity_and_closure(self):
        location = {"artifactLocation": {"uri": "sample.py"}, "region": {"startLine": 7}}
        entry = {"ruleId": "R", "locations": [{"physicalLocation": location}]}
        report = {"version": "2.1.0", "runs": [{"results": [entry, entry]}]}
        coordinates = findings.ingest(report)
        self.assertEqual(coordinates, self.sarif.ingest(report))
        self.assertEqual(coordinates, [("R", "sample.py", 7)])
        rule, uri, line = coordinates[0]
        rows = [dict(asset="synthetic-capacity-pool", rule=rule, location=f"{uri}:{line}", severity=s)
                for s in ("high", "low")]
        self.assertEqual(findings.normalize_assets(rows), self.assets.normalize(rows))
        for policy in (findings, self.assets):
            with self.assertRaises(ValueError):
                policy.transition("remediated", "closed")
            self.assertEqual(policy.transition("remediated", "closed", True), "closed")


if __name__ == "__main__":
    unittest.main(verbosity=2)
