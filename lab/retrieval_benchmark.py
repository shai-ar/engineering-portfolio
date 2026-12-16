"""Deterministic offline evaluation with tenant isolation and no-hit queries."""
import json
from .retrieval import search
from .retrieval_eval import evaluate

DOCUMENTS = (
    ("a", "ledger", "ledger transfer balance"),
    ("a", "retry", "retry circuit breaker recovery"),
    ("a", "trace", "trace span telemetry"),
    ("b", "private", "ledger transfer balance"),
)
QUERIES = (
    ("ledger", "ledger transfer", {"ledger"}),
    ("recovery", "circuit breaker", {"retry"}),
    ("telemetry", "trace span", {"trace"}),
    ("unknown", "unmatched", set()),
)

def benchmark(k=3):
    rows = []
    for name, query, relevant in QUERIES:
        ranked = [doc for doc, score in search(DOCUMENTS, "a", query, k)]
        if any(doc not in {"ledger", "retry", "trace"} for doc in ranked):
            raise AssertionError("tenant isolation violated")
        rows.append({"query": name, "ranked": ranked, **evaluate(ranked, relevant, k)})
    return {"k": k, "queries": rows, "macro": {
        metric: sum(row[metric] for row in rows) / len(rows)
        for metric in ("recall", "mrr", "ndcg")
    }}

if __name__ == "__main__":
    print(json.dumps(benchmark(), indent=2))
