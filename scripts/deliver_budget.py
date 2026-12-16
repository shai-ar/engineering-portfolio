"""Local release rehearsal. Run acceptance before exercising an isolated canary."""
import json
from pathlib import Path
import tempfile
import unittest

from lab.research_budget import Budget

ROOT = Path(__file__).resolve().parents[1]


def rehearse(path):
    """Stop at the first discrepancy. No external actions or deployment."""
    fixture = ROOT / "lessons/004-spec-driven-delivery/change-001.json"
    change = json.loads(fixture.read_text())
    for step in change["steps"]:
        ledger = Budget(path, "pilot", change["budget"], policy=step["policy"])
        decision = ledger.request(step["query"], step["cost"])
        balance = ledger.remaining()
        print(f"v{step['policy']}  {step['query']:6}  {decision:10}  balance={balance}")
        if (decision, balance) != (step["decision"], step["remaining"]):
            raise RuntimeError("stop rollout: observed result differs from the specification")


def main():
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), "test_research_budget.py")
    if not suite.countTestCases():
        raise SystemExit("no acceptance checks discovered")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful() or result.skipped:
        raise SystemExit("acceptance failed")
    with tempfile.TemporaryDirectory() as directory:
        rehearse(Path(directory) / "pilot.db")
    print("Local rollout and rollback verified.")


if __name__ == "__main__":
    main()
