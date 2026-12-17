"""Validate the living contract, check implementation behavior and emit evidence."""
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest

from lab.research_budget import Budget
from lab.research_proposals import propose

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "lessons/004-spec-driven-delivery"
DECISIONS = {"invalid", "denied", "unknown", "granted", "duplicate", "over_limit", "exhausted"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def coverage(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from coverage(item)
        else:
            name = item.id().split(".")[-1]
            yield name, getattr(getattr(item, name, None), "requirements", ())


def verify(spec, tasks, suite):
    require(type(spec.get("version")) is int and spec["version"] == 1, "unsupported specification")
    require(spec.get("open_questions") == [], "resolve open questions before delivery")
    require(bool(spec.get("goal", "").strip()), "missing goal")
    rules = spec["requirements"]
    ids = [r["id"] for r in rules]
    require(ids == [f"REQ-{n:02}" for n in range(1, 7)], "missing or duplicate requirement")
    require([t["id"] for t in tasks] == [f"T{n:02}" for n in range(1, 6)], "invalid task list")
    mapped = [rid for task in tasks for rid in task["requirements"]]
    require(sorted(mapped) == ids, "each requirement needs exactly one task")
    checks = dict(coverage(suite))
    require(sorted(t["test"] for t in tasks) == sorted(checks), "task and test inventory differ")
    for task in tasks:
        require(tuple(task["requirements"]) == checks[task["test"]],
                f"{task['id']} test coverage mismatch")
        path = (ROOT / task["implementation"]).resolve()
        require(path.parent == ROOT / "lab" and path.suffix == ".py" and path.is_file(),
                f"{task['id']} missing implementation")
        require(task["requirements"] and task["deliverable"].strip(), f"{task['id']} incomplete")

    trace = []
    with tempfile.TemporaryDirectory() as tmp:
        for rule in rules:
            rid = rule["id"]
            for field in ("when", "shall"):
                text = rule.get(field)
                require(isinstance(text, str) and text.strip() and
                        not {"todo", "tbd", "fixme"}.intersection(text.lower().split()),
                        f"{rid} incomplete {field}")
            require(rule.get("examples"), f"{rid} missing examples")
            ledger = Budget(Path(tmp) / "trace.db", rid, 5, policy=2)
            for i, example in enumerate(rule["examples"], 1):
                key = f"{rid} example {i}"
                require(isinstance(example, list) and len(example) == 4, f"{key} invalid shape")
                raw, allowed, expected, debit = example
                require(type(raw) is str and type(allowed) is bool and expected in DECISIONS
                        and type(debit) is int and 0 <= debit <= 5, f"{key} invalid contract")
                scopes = frozenset({"search:read"}) if allowed else frozenset()
                before = ledger.remaining()
                actual = propose(raw, scopes, ledger)
                after = ledger.remaining()
                require((actual, before - after) == (expected, debit),
                        f"{key} expected {expected}/{debit}, observed {actual}/{before - after}")
                trace.append(dict(requirement=rid, example=i, decision=actual, balance=after))
    return trace


def main():
    spec = json.loads((GUIDE / "requirements.json").read_text())
    tasks = json.loads((GUIDE / "tasks.json").read_text())
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), "test_research_proposals.py")
    trace = verify(spec, tasks, suite)
    result = unittest.TextTestRunner().run(suite)
    if not result.wasSuccessful() or result.skipped:
        raise SystemExit("proposal checks failed")
    inputs = [GUIDE / name for name in ("requirements.json", "tasks.json", "plan.md", "constitution.md")]
    inputs += [ROOT / path for path in ("lab/research_budget.py", "lab/research_proposals.py",
                                        "lab/ai_security.py", "tests/test_research_proposals.py",
                                        "scripts/verify_research_spec.py")]
    hashes = {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in inputs}
    print(json.dumps(dict(version=spec["version"], inputs=hashes, tasks=tasks,
                          tests=result.testsRun, trace=trace), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
