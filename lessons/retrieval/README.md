# Retrieval lab

Run any row from the repository root with Python 3.11+ using
`python -m lab.retrieval_lessons NAME`. Replace NAME with the first column.
Use `all` for JSON from every experiment. Run the entire track with
`python -m unittest discover -s tests -p 'test_retrieval*.py' -v`.
Each command starts with the same synthetic documents and judgments in
`lab/retrieval_benchmark.py`. No downloads, model credentials or prior runs required.

| Name | Experiment and expected observation | Try changing |
|---|---|---|
| normalize | Case folding and punctuation removal yield ledger and transfer. | Add a hyphen inside transfer. |
| windows | Two overlapping three-word windows preserve circuit breaker. | Set overlap to zero and inspect the last window. |
| postings | The tenant-local inverted index maps transfer to ledger. | Switch to tenant b and compare IDs. |
| bm25 | Lexical scoring retrieves retry for circuit breaker. | Replace both terms with synonyms and observe the miss. |
