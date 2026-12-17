# P006 · Retrieval ranking

[Engineering lessons](../README.md) · [Workshop catalog](../013-engineering-workshop/README.md)

## Where did the second document go?

Search for a payment outage. Hold the corpus, tenant and query fixed while changing only the candidate policy. Run `python -m lessons P006` from the portfolio root.

```pycon
>>> from lab.retrieval_lessons import nearest
>>> query = "payment outage"
>>> exact = nearest(query)
>>> approximate = nearest(query, approximate=True)
>>> exact, approximate
(['ledger', 'retry'], ['ledger'])
>>> sorted(set(exact) - set(approximate))
['retry']
>>> len(set(approximate) & set(exact)) / len(exact)
0.5
```

A ranker cannot recover a document omitted by candidate generation. More buckets may improve recall while increasing scoring work. These topic vectors are hand-built. Compare the [evaluation guide](../007-retrieval-evaluation/README.md) to distinguish candidate coverage from user relevance.

## Experiments and verification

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
| metrics | Move a hit to second place. Recall stays fixed while reciprocal rank halves. | Cut the list at rank one. |
| benchmark | Three perfect queries and one empty judgment yield 0.75 macro scores. | Compare averaging over answerable queries only. |
| isolation | Identical payment queries return disjoint tenant IDs. | Try an unknown scope and expect rejection. |
| serving | A one-result budget truncates fused results to trace. | Request four results and inspect the rejection. |

## Architecture and boundaries

The caller authenticates the tenant before calling serve. That boundary rejects
unknown tenants, empty queries, more than 256 characters and limits outside 1–3.
Both candidate generators scope documents before computing statistics or vectors.
The demonstration uses fixed public fixtures. The lesson CLI exposes both tenants
for comparison and must stay offline. It has no authorization middleware.

The vector experiments use hand-built axes and independent encoders with no
training. Single-bucket pruning illustrates recall loss. It still scans the
tiny fixture and provides no speed guarantee. A persistent index would need
tenant-scoped keys, deletion propagation and atomic version swaps. The benchmark
measures lexical quality only. Keep its judgments separate from training data.

## Retrieval contracts for workshop 001–005

Run `python -m unittest discover -s tests -p 'test_retrieval*.py' -v` from the
repository root. Each command below runs one independent test with both nominal
and adverse inputs. The [fixtures](../../lab/retrieval_benchmark.py) include
two synthetic tenants sharing vocabulary. The [test cases](../../tests/test_retrieval_lessons.py)
add malformed inputs and boundary cases. No external service is involved.

### 001 · Unicode normalization

Run `python -m lessons.workshop 001`. The tokenizer composes Unicode with NFC
before case folding and extracting word characters. This lets decomposed and
precomposed café match without removing accents. Punctuation alone yields no
terms and non-text input raises ValueError. Composition adds a pass over input.
This tokenizer cannot infer word boundaries for every language. Rebuild any
derived postings when changing the normalization rule.

### 002 · Overlapping windows

Run `python -m lessons.workshop 002`. The chunker splits whitespace tokens
and uses cumulative character lengths to price each window before joining it.
Overlap retains context across adjacent windows. It also repeats content.
The test checks a final full window, rejects zero stride and reproduces excessive
expansion with 400 synthetic words. Caps are 100,000 input characters, 10,000
tokens and 1,000,000 output characters. The prefix table costs linear space.
These counts do not measure serialized bytes or model tokens.

### 003 · Inverted postings

Run `python -m lessons.workshop 003`. Select the authenticated tenant before
checking document IDs. Map each unique normalized term to its document IDs.
Repeating a word produces one posting. Identical IDs across tenants are valid,
while duplicates in one tenant and blank scopes fail. An unknown tenant gets
an empty index. Deduplication reduces storage at the cost of term frequencies
and positions. This in-memory index assumes an upstream identity check.

### 004 · BM25 ranking

Run `python -m lessons.workshop 004`. The scorer builds tenant-local counts,
computes document frequencies, normalizes by document length and sorts by
descending score then ID. A synthetic tie selects the smaller ID regardless
of input order. An unmatched query yields no rows. Boolean limits and values
outside 1–100 fail. A scan avoids stale index statistics but recomputes them on
every request. Vocabulary mismatch can still hide relevant documents.

### 005 · Topic representation

Run `python -m lessons.workshop 005`. A fixed dictionary maps distinct terms
to three topic counts. L2 normalization gives payment and outage equal weight.
Repeated terms cannot inflate a coordinate. Unknown input yields a zero vector
and non-text input fails validation. Binary term presence makes the mapping
interpretable while losing word order and frequency. The dictionary needs
manual maintenance and supplies no evidence of learned semantic quality.

## Retrieval contracts for workshop 006–016

Use the command in the second column from the repository root. Each test
pairs a successful example with an adverse case using the shared corpus.

| ID | Command | Architecture, tradeoff and limit |
|---|---|---|
| 006 | `python -m lessons.workshop 006` | Scan unit vectors and sort positive dot products. Exact scoring avoids index maintenance at linear scan cost. Unknown terms have no representation and produce no hit. |
| 007 | `python -m lessons.workshop 007` | Restrict scoring to the strongest topic and compare against exhaustive results. This cuts comparisons but loses the second tied topic. The simulator still visits every item. Unknown queries return nothing. |
| 008 | `python -m lessons.workshop 008` | Encode a profile from up to 100 tenant-visible history IDs and independently encode items. This enables item reuse but loses temporal order. Reject a bare string and ignore inaccessible history. |
| 009 | `python -m lessons.workshop 009` | Rewrite terms before lexical scoring while retaining tenant scope. A small alias table closes known vocabulary gaps but cannot disambiguate context. Unknown words still miss. |
| 010 | `python -m lessons.workshop 010` | Combine reciprocal ranks from lexical and topic search. This avoids calibrating scores but loses score margins. Reject duplicate IDs within a single source. |
| 011 | `python -m lessons.workshop 011` | Stable phrase promotion reorders a supplied candidate list. It preserves prior order within groups but cannot recover omitted items. A reversed candidate fixture checks actual movement. An absent query yields no candidates. |
| 012 | `python -m lessons.workshop 012` | Rank windows then retain each parent once. This diversifies the result at the cost of dropping repeated evidence. An empty window ranking cannot supply parents. |
| 013 | `python -m lessons.workshop 013` | Compare reciprocal rank and discounted gain at fixed recall. Position sensitivity helps measure early hits but binary judgments ignore grades. Duplicates invalidate rankings. |
| 014 | `python -m lessons.workshop 014` | Macro-average four query judgments, including one no-hit case. Each query carries equal weight regardless of traffic. Reject zero cutoff. The small sample cannot predict production relevance. |
| 015 | `python -m lessons.workshop 015` | Validate scope before invoking both rankers. An explicit tenant list simplifies denial tests but requires updating on onboarding. Unknown scopes fail. Caller authentication remains external. |
| 016 | `python -m lessons.workshop 016` | Truncate after fusion to keep response size predictable. This preserves rank order but leaves candidate generation cost unchanged. Reject blank or oversized queries and invalid result limits. |
