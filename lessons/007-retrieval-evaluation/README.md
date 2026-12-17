# P007 · Retrieval evaluation

[Engineering lessons](../README.md) · [Workshop catalog](../013-engineering-workshop/README.md)

## Can recall hide a worse first result?

A search release moves the only relevant result down one position. Hold the cutoff at two, then tighten it to one. Run `python -m lessons P007` from the portfolio root.

```pycon
>>> from lab.retrieval_eval import evaluate
>>> def score(ids, k):
...     result = evaluate(ids, {"fix"}, k)
...     return result["recall"], result["mrr"], round(result["ndcg"], 3)
>>> score(["fix", "other"], 2)
(1.0, 1.0, 1.0)
>>> score(["other", "fix"], 2)
(1.0, 0.5, 0.631)
>>> score(["other", "fix"], 1)
(0.0, 0.0, 0.0)
```

The tuples show recall, reciprocal rank and nDCG. Full recall at two hides the extra inspection required of a reader. Choose the cutoff to match the visible results and examine individual queries before aggregating. The [implementation](../../lab/retrieval_eval.py) uses binary judgments.

## Experiments and verification

Evaluate a single ranked query against synthetic binary relevance judgments using Recall@K, reciprocal rank and normalized discounted cumulative gain. Mean reciprocal rank requires averaging across queries. The evaluator consumes at most K ranked IDs (1–100), rejects duplicates within that prefix and scores empty judgments as zero. Relevance judgments are materialized in memory.

Run the [evaluation tests](../../tests/test_retrieval_eval.py) from the repository root.

```sh
python -m unittest discover -s tests -p test_retrieval_eval.py -v
```

## Compare multiple queries

Run `python -m lab.retrieval_benchmark` to see per-query results and macro averages. Three queries have perfect rankings. A fourth has no relevant document and scores zero by convention. Each macro score is therefore 0.75. The experiment uses binary judgments and a small authorized corpus. It cannot estimate production relevance.

[Retrieval lab](../006-retrieval-ranking/README.md) · [Benchmark design](../../docs/retrieval-benchmark.md)
