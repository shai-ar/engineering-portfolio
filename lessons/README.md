# Engineering lessons

[Portfolio](../README.md) · [Workshop catalog](workshop/README.md) · [Module library](https://github.com/shai-ar/engineering-intelligence-lab/blob/main/LIBRARY.md)

Choose a project below to follow one system through design, failure and recovery. For a smaller exercise, pick an ID from the workshop.

## Three project guides

| Guide | Experiment | Evidence to inspect |
|---|---|---|
| [P001 · Concurrent transactions](001-concurrent-transactions/README.md) | Race independent writers against the same SQLite ledger. | Exactly two balanced postings per accepted transfer. |
| [P002 · Versioned events](002-event-contract/README.md) | Stop a process on either side of a commit and deliver the event again. | Only a previously uncommitted event is accepted again. |
| [P003 · Distributed resilience](003-distributed-resilience/README.md) | Compare retries with breaker admission during an outage. | Downstream attempts, first recovery tick and tail latency. |

## Workshop paths

Workshop IDs are independent of the three project directory numbers. From the repository root, run `python -m lessons.workshop 020` to check whether four competing callers can consume the same approval.

| Topic | Guide | Try this ID |
|---|---|---|
| Retrieval | [Lexical search, ranking and evaluation](retrieval/README.md) | `007` · approximate search |
| Security | [Approval lifecycle](approvals/README.md) | `020` · one-time consumption |
| Algorithms | [Routing, range queries and caching](algorithms/README.md) | `021` · cache pressure |
| Databases | [SQLite isolation and rollback](persistence/README.md) | `026` · savepoints |
| Product engineering | [Usage pricing](rating/README.md) | `029` · late corrections |
| Reliability | [Availability and latency](reliability/README.md) | `036` · quorum latency |

The [full catalog](workshop/README.md) includes all twelve subjects, the required exercise assignments and reproduction commands.
