# Engineering workshop

Run any of the 181 exercises from the repository root with Python 3.11+ and
SQLite. Each uses synthetic data and runs offline. No package install is required.

```sh
python -m lessons.workshop list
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
demos in the retrieval lab. For 037–181 the Python prompts and expected output
in each section form one executable example. Each starts with a fresh namespace.

## Required curriculum

The core command runs 150 exercises across twelve subjects. The all command
also runs 31 electives retained under their original IDs. Use the same
three-digit command for any row. The [assignment file](core.tsv) is checked
for quotas, duplicate assignments and missing IDs during test discovery.
Independent review of the objectives and evidence is still required.

| Subject | Required | IDs |
|---|---:|---|
| Computational foundations | 12 | 021-024, 037-044 |
| Systems programming | 10 | 057-061, 097-101 |
| Software design | 12 | 142-146, 151-157 |
| Databases | 12 | 025-028, 072-079 |
| API and integration | 14 | 062-066, 082-086, 158-161 |
| Distributed systems | 14 | 035-036, 087-091, 162-168 |
| Data engineering | 12 | 052-056, 067-068, 117-121 |
| Platform and reliability | 12 | 033-034, 092-096, 112-116 |
| Security | 12 | 017-020, 102-106, 169-171 |
| Architecture | 10 | 172-181 |
| AI, retrieval and agents | 16 | 001-016 |
| Applied research | 14 | 029-032, 122-126, 132-136 |

## All exercises

| Workshop IDs | Topic |
|---|---|
| 001–016 | [Retrieval](../retrieval/README.md) |
| 017–020 | [Approval lifecycle](../approvals/README.md) |
| 021–024 | [Algorithm experiments](../algorithms/README.md) |
| 025–028 | [Persistence](../persistence/README.md) |
| 029–032 | [Usage rating](../rating/README.md) |
| 033–036 | [Reliability](../reliability/README.md) |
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

## Verification

The all command runs the complete workshop in one process. The unittest command
checks the inventory and invokes each ID in its own interpreter with a timeout.
Ordinary repository test discovery includes these checks. A skipped exercise,
missing ID, duplicate title or mismatched output fails verification.

To edit a worked example, keep one numbered heading, an explanation, a prediction
or variation, and a checked output. Only run examples from trusted revisions.
Python examples execute with the permissions of your local interpreter.
