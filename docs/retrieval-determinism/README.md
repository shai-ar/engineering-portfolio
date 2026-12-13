# Deterministic lexical retrieval

The tenant-scoped BM25 baseline accumulates query terms in sorted order to avoid hash-seed-dependent floating-point rounding. Foreign tenant documents must not affect ranking or scores.

From the repository root:

```sh
python -m unittest discover -s tests -p test_retrieval_determinism.py -v
```

The tests compare eight Python hash seeds and a synthetic foreign corpus. This is a local lexical baseline, not authentication, semantic retrieval or a production performance claim. Cross-platform bitwise equality is not guaranteed.
