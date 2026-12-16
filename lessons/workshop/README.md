# Engineering workshop

Run any of the 150 exercises from the repository root with Python 3.11+ and
SQLite. Each uses synthetic data and runs offline. No package install is required.

```sh
python -m lessons.workshop list
python -m lessons.workshop 043
python -m lessons.workshop all
python -m unittest discover -s tests -p test_workshop.py -v
```

For example, 043 asks you to identify a cycle in a build graph. First predict
which tasks are blocked. Run the command to see the example and check the result.
Remove the reverse edge in a scratch copy and compare the schedule.

The three-digit numbers are local to this workshop. They leave the existing
portfolio lesson numbers unchanged. Exercises 001–036 run the original test
methods mapped in [existing.tsv](existing.tsv). The first 16 also have JSON
demos in the retrieval lab. For 037–150 the Python prompts and expected output
in each section form one executable example. Each starts with a fresh namespace.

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

## Verification

The all command runs the complete workshop in one process. The unittest command
checks the inventory and invokes each ID in its own interpreter with a timeout.
Ordinary repository test discovery includes these checks. A skipped exercise,
missing ID, duplicate title or mismatched output fails verification.

To edit a worked example, keep one numbered heading, an explanation, a prediction
or variation, and a checked output. Only run examples from trusted revisions.
Python examples execute with the permissions of your local interpreter.
