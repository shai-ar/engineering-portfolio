# Offline retrieval evaluation

Evaluate a single ranked query against synthetic binary relevance judgments using Recall@K, reciprocal rank and normalized discounted cumulative gain. Mean reciprocal rank requires averaging across queries. The evaluator consumes at most K ranked IDs (1–100), rejects duplicates within that prefix and scores empty judgments as zero. Relevance judgments are materialized in memory.

From the repository root:

```sh
python -m unittest discover -s tests -p test_retrieval_eval.py -v
```

Four isolated tests passed locally on December 13, 2026. Full repository CI is a separate gate. This is not a production quality estimate or graded relevance evaluation. Use tenant-scoped judgments and rankings supplied by the caller.

Milestone: December 15 retrieval foundations; coordination: #2.
