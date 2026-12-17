# P013 · Engineering workshop

[Engineering lessons](../README.md) · [Module guide](../../docs/modules.md)

## Which exercises count toward a module?

A contributor wants to add an elective without altering required assignments. Compare the catalog with the module manifest. Run `python -m lessons P013` from the portfolio root.

```pycon
>>> from lessons.workshop.__main__ import catalog
>>> from lessons.workshop.modules import load_modules
>>> required = {i for module in load_modules().values() for i in module.ids}
>>> available = {row[0] for row in catalog()}
>>> len(required), len(available - required), required <= available
(150, 113, True)
>>> "007" in required, "253" in required
(True, False)
```

The manifest controls required membership independently of file order. A valid ID can still be elective. Run `python -m lessons.workshop 253` to see a model contract exercise and `python -m lessons.workshop M11` to check the required retrieval set.

## Experiments and verification

Run any of the 263 exercises from the repository root with Python 3.11+ and
SQLite. Each uses synthetic data and runs offline. No package install is required.

```sh
python -m lessons.workshop list
python -m lessons.workshop ai-essentials
python -m lessons.workshop 043
python -m lessons.workshop core
python -m lessons.workshop all
python -m unittest discover -s tests -p test_workshop.py -v
```

For example, 043 asks you to identify a cycle in a build graph. First predict
which tasks are blocked. Run the command to see the example and check the result.
Remove the reverse edge in a scratch copy and compare the schedule.

The three-digit numbers are local to this workshop. They leave the existing
portfolio lesson numbers unchanged. Exercises 001–036 run the original test
methods mapped in [existing.tsv](existing.tsv). The first 16 also have JSON
demos in the retrieval lab. For 037–263 the Python prompts and expected output
in each section form one executable example. Each starts with a fresh namespace.

## Required curriculum

The core command runs 150 exercises across twelve modules. The all command
also runs 113 electives, including 70 fundamentals exercises and 12 on software essentials for AI systems. Use the same
three-digit command for any row. The [assignment file](core.tsv) is checked
for quotas, duplicate assignments and missing IDs during test discovery.
Independent review of the objectives and evidence is still required.

Run `python -m lessons.workshop modules` to list the modules. Use a code such as
`python -m lessons.workshop M04` to run one module. See the [module guide](../../docs/modules.md) for naming and extension rules.

| Module | Required | IDs |
|---|---:|---|
| M01 · Computational foundations | 12 | 021-024, 037-044 |
| M02 · Systems programming | 10 | 057-061, 097-101 |
| M03 · Software design | 12 | 142-146, 151-157 |
| M04 · Database engineering | 12 | 025-028, 072-079 |
| M05 · API and integration | 14 | 062-066, 082-086, 158-161 |
| M06 · Distributed systems | 14 | 035-036, 087-091, 162-168 |
| M07 · Data engineering | 12 | 052-056, 067-068, 117-121 |
| M08 · Platform and reliability | 12 | 033-034, 092-096, 112-116 |
| M09 · Security engineering | 12 | 017-020, 102-106, 169-171 |
| M10 · System architecture | 10 | 172-181 |
| M11 · Retrieval and agents | 16 | 001-016 |
| M12 · Applied research | 14 | 029-032, 122-126, 132-136 |

## All exercises

| Workshop IDs | Topic |
|---|---|
| 001–016 | [Retrieval](../006-retrieval-ranking/README.md) |
| 017–020 | [Approval lifecycle](../008-approval-lifecycle/README.md) |
| 021–024 | [Algorithm experiments](../009-algorithm-design/README.md) |
| 025–028 | [Persistence](../010-sqlite-isolation/README.md) |
| 029–032 | [Usage rating](../011-usage-pricing/README.md) |
| 033–036 | [Reliability](../012-reliability-models/README.md) |
| 037–041 | [Searching ordered data](037-sequences.md) |
| 042–046 | [Graph scheduling and connectivity](042-graphs.md) |
| 047–051 | [Dynamic programming and greedy choices](047-dynamic.md) |
| 052–056 | [Streaming computations](052-streams.md) |
| 057–061 | [Binary data and framing](057-encoding.md) |
| 062–066 | [Interchange contracts](062-interchange.md) |
| 067–071 | [Time and scheduling](067-time.md) |
| 072–076 | [Relational queries](072-sql.md) |
| 077–081 | [Storage constraints and access paths](077-storage.md) |
| 082–086 | [Order integration and replay](082-orders.md) |
| 087–091 | [Transactional messaging](087-messaging.md) |
| 092–096 | [Flow control and admission](092-flow.md) |
| 097–101 | [Coordinating concurrent work](097-concurrency.md) |
| 102–106 | [Defensive application boundaries](102-policy.md) |
| 107–111 | [Offline agent orchestration](107-orchestration.md) |
| 112–116 | [Operational measurements](112-telemetry.md) |
| 117–121 | [Data pipeline quality](117-pipelines.md) |
| 122–126 | [Statistical reasoning](122-statistics.md) |
| 127–131 | [Model training fundamentals](127-learning.md) |
| 132–136 | [Prediction and decision quality](132-evaluation.md) |
| 137–141 | [Numerical inference](137-inference.md) |
| 142–146 | [Software verification techniques](142-verification.md) |
| 147–150 | [Release engineering](147-release.md) |
| 151–154 | [Domain design](151-design.md) |
| 155–157 | [Composition and lifecycle](155-composition.md) |
| 158–161 | [HTTP and integration contracts](158-api.md) |
| 162–165 | [Replication and coordination](162-replication.md) |
| 166–168 | [Distributed delivery](166-delivery.md) |
| 169–171 | [Defensive access controls](169-security.md) |
| 172–176 | [Architecture boundaries](172-boundaries.md) |
| 177–181 | [Architecture sizing and recovery](177-capacity.md) |

## Fundamentals

Run `python -m lessons.workshop fundamentals` for all 70 electives below.
Start with 182 to see why a negative offset belongs to the previous page.
Compare 194 with 052 to connect rounding error to streaming averages.
Finish with 249 and explain why occasional expensive copies can still give
constant amortized insertion cost. Each ID runs independently.

| IDs | Topic |
|---|---|
| 182–186 | [Integer arithmetic](182-integer-arithmetic.md) |
| 187–191 | [Bits and masks](187-bits-and-masks.md) |
| 192–196 | [Numerical precision](192-numerical-precision.md) |
| 197–201 | [Logic and sets](197-logic-and-sets.md) |
| 202–206 | [Text representation](202-text-representation.md) |
| 207–211 | [Sequence boundaries](207-sequence-boundaries.md) |
| 212–216 | [References and mutation](212-references-and-mutation.md) |
| 217–221 | [Counting and indexing](217-counting-and-indexing.md) |
| 222–226 | [Ordering and selection](222-ordering-and-selection.md) |
| 227–231 | [Iteration and streams](227-iteration-and-streams.md) |
| 232–236 | [Discrete mathematics](232-discrete-mathematics.md) |
| 237–241 | [Vectors and matrices](237-vectors-and-matrices.md) |
| 242–246 | [Stacks and queues](242-stacks-and-queues.md) |
| 247–251 | [Algorithm costs](247-algorithm-costs.md) |

## Software essentials for AI systems

Run `python -m lessons.workshop ai-essentials` for the complete track or use one ID.
The [learning path](../README.md#software-essentials-for-ai-systems) follows a synthetic ticket router from input validation to a release decision. Model responses are fixed fixtures. The tests evaluate software behavior, not model quality.

| IDs | Topic |
|---|---|
| 252–255 | [Model contracts](252-model-contracts.md) |
| 256–259 | [Inference reliability](256-inference-reliability.md) |
| 260–263 | [Evaluation and release decisions](260-evaluation-decisions.md) |

## Verification

The all command runs the complete workshop in one process. The unittest command
checks the inventory and invokes each ID in its own interpreter with a timeout.
Ordinary repository test discovery includes these checks. A skipped exercise,
missing ID, duplicate title or mismatched output fails verification.

To edit a worked example, keep one numbered heading, an explanation, a prediction
or variation, and a checked output. Only run examples from trusted revisions.
Python examples execute with the permissions of your local interpreter.

## Design notes for the original experiments

For 001–016 see the [retrieval contracts](../006-retrieval-ranking/README.md). For each
row below run `python -m lessons.workshop` followed by its three-digit ID.
Use the topic links above for the fixtures and expected observations.

| ID | Architecture, tradeoff and limit |
|---|---|
| 017 | A trusted clock checks expiry after writer admission. Serialization avoids stale time checks but makes consumption sensitive to lock waits. |
| 018 | Type checks precede SQLite binding to avoid numeric coercion. Callers must normalize identities explicitly. |
| 019 | A grant binds all four action fields in one predicate. Exact matching prevents substitution but offers no hierarchy or delegation. |
| 020 | A conditional delete admits one winner across connections. Subsequent external effects still need idempotency. |
| 021 | An ordered map promotes cache hits in constant expected time. A working set larger than capacity can evict every next request. |
| 022 | A Fenwick tree stores partial sums to answer range queries in logarithmic time. Its fixed index range precludes arbitrary insertion. |
| 023 | Dijkstra relaxation keeps stale heap entries to avoid decrease-key operations. This costs memory and requires nonnegative weights. |
| 024 | A monotonic serial breaks priority ties without comparing heterogeneous nodes. It does not impose a business priority on equal-cost paths. |
| 025 | A version predicate detects stale inventory writes without holding a reservation across calls. Retrying requires rechecking the business intent. |
| 026 | Nested savepoints roll back an optional bundle locally. They cannot compensate an external shipment. |
| 027 | A WAL snapshot preserves a stable view during writes. Upgrading a stale reader requires a fresh transaction. |
| 028 | Immediate admission reveals contention before work starts but limits writers to one per database. |
| 029 | Reprice both quantities under a frozen tariff to compute the delta. Changing tariffs mid-period needs version history. |
| 030 | Difference adjacent invoice totals to recover marginal prices. Exhaustive probing scales with the range of usage. |
| 031 | Comparing two charge functions reveals affected cohorts. A finite sample cannot estimate population revenue without usage weights. |
| 032 | Pool usage before applying tiers to retain a period discount. The aggregation must preserve currency and period boundaries. |
| 033 | Injected waits isolate retry timing from the OS. Simulated delays exclude service time and real contention. |
| 034 | Sum remaining failures across windows to preserve denominator weights. This assumes a common target and disjoint requests. |
| 035 | A shared logical clock simplifies repair after partition but masks real clock drift and can discard concurrent updates. |
| 036 | The order statistic estimates parallel quorum latency. It excludes coordination overhead, retries and failure detection. |
