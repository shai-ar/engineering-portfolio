# Offline retrieval benchmark

Run `python -m lab.retrieval_benchmark` and `python -m unittest discover -s tests -p test_retrieval_benchmark.py -v` from the repository root.

Four synthetic queries cover three relevant documents and one unmatched query. A second tenant contains a matching document that must not appear in results. Macro recall, reciprocal rank and binary nDCG at k=3 are expected to equal 0.75 because the unmatched query scores zero by convention. These are fixture expectations, not measured production quality. This lexical baseline does not evaluate semantic retrieval, graded relevance, latency or authentication. See #37.
