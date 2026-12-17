# P005 · Retrieval primitives

[Engineering lessons](../README.md) · [Workshop catalog](../013-engineering-workshop/README.md)

## Will splitting a document hide a phrase?

A runbook contains the phrase “circuit breaker” across a three-word boundary. Compare two chunking policies before changing the ranker. Run `python -m lessons P005` from the portfolio root.

```pycon
>>> from lab.retrieval_primitives import chunks, fuse
>>> source = "reset the circuit breaker safely"
>>> def hits(overlap):
...     return [part for part in chunks(source, 3, overlap) if "circuit breaker" in part]
>>> hits(0)
[]
>>> hits(1)
['circuit breaker safely']
>>> fuse([["reset", "safety"], ["limits", "safety"]])[0]
'safety'
```

Overlap repeats a token and restores a candidate. Fusion can reward agreement only among returned IDs. Try a four-word phrase with the same window size and explain why additional overlap cannot contain it. Continue to [candidate selection](../006-retrieval-ranking/README.md).

## Experiments and verification

Read [the implementation](../../lab/retrieval_primitives.py) alongside the [boundary tests](../../tests/test_retrieval_primitives.py).

| Experiment | Prediction | Constraint |
|---|---|---|
| Split five words into windows of three with one word of overlap | Two windows share the middle word. | The overlap must be smaller than the window so each step advances. The splitter uses whitespace. |
| Fuse two rankings with the same second choice | Two contributions can outweigh a single first-place rank. | Each list needs unique IDs. Authorize candidates before combining lists. |

```sh
python -m unittest discover -s tests -p test_retrieval_primitives.py -v
```

The tests cover overlap, empty input, agreement, duplicate IDs and bounds. Production relevance and latency require separate measurements.
