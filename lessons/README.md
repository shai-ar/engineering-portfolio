# Engineering lessons

[Portfolio](../README.md) · [Workshop catalog](workshop/README.md) · [Module library](https://github.com/shai-ar/engineering-intelligence-lab/blob/main/LIBRARY.md)

Choose a project below to follow one system through design, failure and recovery. For a smaller exercise, pick an ID from the workshop.

## Three project guides

| Guide | Experiment | Evidence to inspect |
|---|---|---|
| [P001 · Concurrent transactions](001-concurrent-transactions/README.md) | Race independent writers against the same SQLite ledger. | Exactly two balanced postings per accepted transfer. |
| [P002 · Versioned events](002-event-contract/README.md) | Stop a process on either side of a commit and deliver the event again. | Only a previously uncommitted event is accepted again. |
| [P003 · Distributed resilience](003-distributed-resilience/README.md) | Compare retries with breaker admission during an outage. | Downstream attempts, first recovery tick and tail latency. |

## Source-to-lesson map: resource allocation and vulnerability management

These two specialist repositories are **reference cases**, not additional copies of the portfolio lessons. The portfolio owns the learning path and its cross-project compatibility checks; each specialist repository owns its domain implementation, tests, ADRs and development history.

| Source case | Portfolio learning path | Reused implementation and evidence | Engineering decision / limit |
|---|---|---|---|
| [Enterprise Resource Allocation Architecture](https://github.com/shai-ar/enterprise-resource-allocation-architecture) — booking retries | **M04 · Database engineering** and [P001 concurrent transactions](001-concurrent-transactions/README.md) | [Booking model](https://github.com/shai-ar/enterprise-resource-allocation-architecture/blob/main/booking.py), [transaction case study](../docs/resource-allocation.md), [pinned cross-project checks](../scripts/check_case_studies.py) | Atomic inventory decrement plus reservation; tenant-scoped idempotency key and conflicting-retry rejection. Caller-supplied tenant identity is not authentication. |
| [Enterprise Resource Allocation Architecture](https://github.com/shai-ar/enterprise-resource-allocation-architecture) — expiring holds | **M10 · System architecture**, [P002 event/recovery thinking](002-event-contract/README.md) and [approval lifecycle](approvals/README.md) | [Hold model](https://github.com/shai-ar/enterprise-resource-allocation-architecture/blob/main/holds.py), [hold state machine](https://github.com/shai-ar/enterprise-resource-allocation-architecture/blob/main/docs/holds.md), [allocation decision guide](../docs/resource-allocation.md) | Expiry releases inventory once; replays must not extend a live hold. Booking and holds are separate databases, so a hold-to-booking confirmation is **not atomic**. |
| [Vulnerability Management](https://github.com/shai-ar/vulnerability-management) — finding identity and remediation | **M07 · Data engineering**, **M09 · Security engineering** and [security case studies](../docs/security-cases.md) | [Original finding model](https://github.com/shai-ar/vulnerability-management/blob/main/findings.py), shared portfolio [findings API](../lab/findings.py), [fixture and lifecycle tests](../tests/test_findings.py) | Asset/rule/location fingerprints and highest-severity deduplication support deterministic triage. Closure requires trusted verification input; the pure functions do not verify its provenance or operate a persistent ticket workflow. |

**Avoiding redundant implementations.** Build new allocation logic in the allocation repository and scanner ingestion/remediation extensions in the vulnerability repository. Reuse `lab.findings` for portfolio exercises rather than copying the original normalizer; `normalize_assets` preserves the asset/rule/location contract. The resource allocation and hold models are *not* imported as a production service or combined into one transaction. [M10 allocation architecture](../docs/resource-allocation.md) and [M09 finding triage](../docs/security-cases.md) remain the canonical detailed explanations, including pinned upstream revisions and known limitations.

**Reproduce and interpret evidence.** With Python 3.11+ and sibling source repositories cloned as described in [the resource allocation guide](../docs/resource-allocation.md#reproduce-the-checks), run `python scripts/check_case_studies.py` from the portfolio root. It tests booking replay/tenant keys, hold expiry and fixture-based finding compatibility against pinned commits. Separately run `python -m unittest discover -s tests -p test_findings.py -v` for the shared findings lifecycle. These are bounded synthetic checks; they do not prove authenticated tenancy, production vulnerability remediation, or an end-to-end resource allocation workflow. Review the [engineering tradeoff matrix](../docs/engineering-approach.md) before extending either system.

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
