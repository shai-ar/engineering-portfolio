"""Synthetic findings adapted from shai-ar/vulnerability-management."""
import unittest

from lab.findings import ingest, normalize, normalize_assets, transition


def fixture(line=1, levels=("error", "note")):
    physical = {"artifactLocation": {"uri": "sample.py"}, "region": {"startLine": line}}
    results = [{"ruleId": "R", "level": level, "locations": [{"physicalLocation": physical}]}
               for level in levels]
    return {"version": "2.1.0", "runs": [{"results": results}]}


class FindingTests(unittest.TestCase):
    def test_strict_coordinates_and_priority(self):
        for levels in (("error", "note"), ("note", "error")):
            report = fixture(levels=levels)
            self.assertEqual(ingest(report), [("R", "sample.py", 1)])
            self.assertEqual([row["priority"] for row in normalize(report)], ["high"])

    def test_bad_fixtures(self):
        for report in ({"version": "1"}, fixture(False), fixture(0), fixture("1"),
                       dict(fixture(), runs=[{}]), fixture(levels=["note"] * 10001)):
            with self.assertRaises(ValueError):
                ingest(report)

    def test_asset_identity_and_priority(self):
        row = dict(asset="a", rule="r", location="x", severity="low")
        high = dict(row, severity="high")
        other = dict(row, asset="b")
        result = normalize_assets([high, row, other])
        self.assertEqual(result, normalize_assets([other, row, high]))
        self.assertEqual([(r["asset"], r["rank"]) for r in result], [("a", 2), ("b", 0)])
        self.assertEqual(result[0]["id"], normalize_assets([row])[0]["id"])
        for bad in (dict(row, asset=""), dict(row, severity="unknown")):
            with self.assertRaises(ValueError):
                normalize_assets([bad])

    def test_verified_closure(self):
        state = "open"
        for target in ("triaged", "remediated", "closed", "open"):
            state = transition(state, target, verified=target == "closed")
        self.assertEqual(state, "open")
        for source, evidence in (("open", True), ("remediated", False), ("remediated", 1)):
            with self.assertRaises(ValueError):
                transition(source, "closed", evidence)
