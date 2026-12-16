# Retrieval primitives

Two independent exercises using Python standard library and synthetic inputs.

## Chunking
Overlapping whitespace windows preserve boundary context at the cost of duplicate tokens. Run `python -c "from lab.retrieval_primitives import chunks; print(chunks('a b c d e',3,1))"`. Expected: two windows, sharing c. This is not a model tokenizer or semantic splitter.

## Reciprocal rank fusion
Combine ranked lists using reciprocal rank contributions, avoiding incompatible raw score scales. Run `python -c "from lab.retrieval_primitives import fuse; print(fuse([['a','b'],['c','b']]))"`. Expected: b, a, c. Inputs must already be authorized and use consistent document IDs. Fusion does not authenticate tenants or establish relevance.

## Verification
`python -m unittest discover -s tests -p test_retrieval_primitives.py -v`

The tests cover overlap, empty input, agreement, duplicate IDs and bounds. No production retrieval quality or latency claim.
