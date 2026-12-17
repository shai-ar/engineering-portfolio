"""Compare BUD-05 to two implementations, step by step. Requires Node.js."""
import json
from pathlib import Path
import subprocess
import tempfile

from lab.research_budget import Budget
from scripts.verify_research_spec import GUIDE


def check(change):
    steps = change["steps"]
    if not steps:
        raise ValueError("BUD-05 requires at least one request")
    data = {"budget": change["budget"], "cap": change["cap"],
            "requests": [{k: row[k] for k in ("policy", "query", "cost")} for row in steps]}
    result = subprocess.run(["node", str(GUIDE / "replay.mjs")], input=json.dumps(data),
                            capture_output=True, check=True, timeout=10, text=True)
    reference = json.loads(result.stdout)
    trace = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, (step, js) in enumerate(zip(steps, reference, strict=True), 1):
            ledger = Budget(Path(tmp) / "pilot.db", "pilot", data["budget"], policy=step["policy"])
            actual = {"decision": ledger.request(step["query"], step["cost"]),
                      "remaining": ledger.remaining()}
            expected = {key: step[key] for key in actual}
            if actual != expected or js != expected:
                raise ValueError(f"BUD-05 step {i}: expected {expected}, Python {actual}, JS {js}")
            trace.append(actual)
    return trace


if __name__ == "__main__":
    fixture = json.loads((GUIDE / "change-001.json").read_text())
    print(json.dumps(check(fixture), indent=2))
