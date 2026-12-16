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
| representation | L2 normalization gives payment and outage equal weight. | Compare an unknown term to a single topic. |
| exact | Exhaustive cosine search maps payment to ledger via the topic dictionary. | Remove payment from the dictionary. |
| ann | Probing only the strongest topic bucket loses one of two exact hits, giving 0.5 recall. | Probe both tied buckets. |
| towers | Encode user history separately from items and compare by dot product. Retry outranks trace by vocabulary coverage. | Replace history with an inaccessible item and observe cold start. |
| expansion | Rewrite outage as recovery to recover a lexical miss. | Remove the alias and measure recall. |
| fusion | Reciprocal rank fusion puts trace first and adds ledger for payment. | Compare each candidate list separately. |
| rerank | Promote literal phrase matches while preserving other candidates. | Reverse the phrase and compare. |
| diversity | Collapse two matching circuit windows to one parent alongside trace. | Reduce the window cutoff and check parent coverage. |
