# Offline retrieval evaluation

Evaluate a single ranked query against synthetic binary relevance judgments using Recall@K, reciprocal rank and normalized discounted cumulative gain. Mean reciprocal rank requires averaging across queries. The evaluator consumes at most K ranked IDs (1–100), rejects duplicates within that prefix and scores empty judgments as zero. Relevance judgments are materialized in memory.

From the repository root:

```sh
python -m unittest discover -s tests -p test_retrieval_eval.py -v
```

## Compare multiple queries

Run `python -m lab.retrieval_benchmark` to see per-query results and macro averages. Three queries have perfect rankings. A fourth has no relevant document and scores zero by convention. Each macro score is therefore 0.75. The experiment uses binary judgments and a small authorized corpus. It cannot estimate production relevance.

[Retrieval lab](../retrieval/README.md) · [Benchmark design](../../docs/retrieval-benchmark.md)
