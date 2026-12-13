"""Collect structured service logs into a portable JSON trace bundle."""
import json
import sys

def collect(lines):
    traces = {}
    for line in lines:
        if "span=" not in line:
            continue
        try:
            record = json.loads(line.split("span=", 1)[1])
            if not isinstance(record, dict):
                continue
            trace = record["trace_id"]
            identity = record["span_id"]
            if not isinstance(trace, str) or not isinstance(identity, str):
                continue
        except (ValueError, KeyError, TypeError):
            continue
        traces.setdefault(trace, {})[identity] = record
    return {trace: {"spans": list(records.values()),
                    "missing_parents": sorted({r["parent_id"] for r in records.values()
                        if isinstance(r.get("parent_id"), str) and r["parent_id"] not in records})}
            for trace, records in traces.items()}

if __name__ == "__main__":
    json.dump(collect(sys.stdin), sys.stdout, indent=2)
    print()
