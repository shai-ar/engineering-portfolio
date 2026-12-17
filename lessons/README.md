# Engineering lessons

[Portfolio](../README.md) · [Workshop catalog](013-engineering-workshop/README.md) · [Module library](https://github.com/shai-ar/engineering-intelligence-lab/blob/main/LIBRARY.md)

Choose a project to study an entire system, a module to practice one discipline, or an exercise to test one decision. Run commands from the repository root with Python 3.11+ and SQLite. The workshop uses synthetic data and runs offline.

## Run a project

```sh
python -m lessons list
python -m lessons P006
python -m lessons all
```

The first command lists all 13 projects. P006 prints and checks the search example in its README. The last command checks every project example. Each runs in a fresh Python namespace. Run examples only from a trusted checkout.

**[Browse all project guides](#project-guides)** · [Choose a workshop exercise](#workshop-paths) · [Naming conventions](#naming-conventions)

**[Spec-driven software delivery](004-spec-driven-delivery/README.md)** follows one feature from written requirements through a failing test, implementation, release rehearsal and rollback. Run `python -m scripts.deliver_budget` to try it.

[Govern model-proposed searches](004-spec-driven-delivery/governance.md) through six requirements, a five-task plan and executable checks. Run `python -m scripts.verify_research_spec` for the decision trace.

[Eight-module SDD field guide](004-spec-driven-delivery/field-guide.md) · [GitHub Spec Kit, OpenSpec, MySpec and Kiro compared](004-spec-driven-delivery/tooling.md)

## Software essentials for AI systems

A support team wants to route tickets automatically. What should the application do when the model returns a plausible answer in the wrong format, the stream stops early or a new release hurts a small group of users?

| Step | Engineering question | Exercises |
|---|---|---|
| 1 · Define the contract | Which inputs, outputs and evidence can we trust? | [252–255 · Model contracts](013-engineering-workshop/252-model-contracts.md) |
| 2 · Handle failure | How do we bound context, cache entries, time and partial responses? | [256–259 · Inference reliability](013-engineering-workshop/256-inference-reliability.md) |
| 3 · Evaluate a change | Which results justify a release or a handoff to a reviewer? | [260–263 · Evaluation and release decisions](013-engineering-workshop/260-evaluation-decisions.md) |

```sh
python -m lessons.workshop 253
python -m lessons.workshop ai-essentials
```

Start with 253. Predict what happens when the score is `true` instead of a number. The first command shows the worked example and checks it. The second runs all twelve exercises. No model download or API key is needed.

## Naming conventions

| Kind | Example | How to use it |
|---|---|---|
| Project guide | P001 · Concurrent transactions | Run `python -m lessons P001` to check the example in `001-concurrent-transactions/`. |
| Module | M11 · Retrieval and agents | Run `python -m lessons.workshop M11` for the required exercises. |
| Exercise | 001 | Run the three-digit ID. Exercise 001 belongs to retrieval, independently of P001. |
| Elective track | `ai-essentials` | Run the lowercase, hyphenated name. Use `fundamentals` for the 70 general computing exercises. |

Every project uses `NNN-topic-name/` and a matching `PNNN · Title` heading. Keep published IDs stable. Use sentence case for titles and lowercase hyphenated names for directory slugs. The project code, module code and exercise ID are separate identifiers.

Group three to five exercises per workshop file, prefix the filename with its first ID and start each heading with its three-digit ID. For example, `252-model-contracts.md` opens with `252 Detect a missing input field`. See the [module guide](../docs/modules.md) for assignment and verification rules.

## Project guides

| Guide | Experiment | Evidence to inspect |
|---|---|---|
| [P001 · Concurrent transactions](001-concurrent-transactions/README.md) | Race independent writers against the same SQLite ledger. | Exactly two balanced postings per accepted transfer. |
| [P002 · Versioned events](002-event-contract/README.md) | Stop a process on either side of a commit and deliver the event again. | Only a previously uncommitted event is accepted again. |
| [P003 · Distributed resilience](003-distributed-resilience/README.md) | Compare retries with breaker admission during an outage. | Downstream attempts, first recovery tick and tail latency. |
| [P004 · Spec-driven software delivery](004-spec-driven-delivery/README.md) | Specify a shared agent budget, change its policy and rehearse rollback. | A failing change request, concurrent grants and retained balances. |
| [P005 · Retrieval primitives](005-retrieval-primitives/README.md) | Preserve phrases across chunk boundaries. | A missed phrase and a recovered candidate. |
| [P006 · Retrieval ranking](006-retrieval-ranking/README.md) | Compare exhaustive search with single-bucket retrieval. | The missing document and candidate recall. |
| [P007 · Retrieval evaluation](007-retrieval-evaluation/README.md) | Move a relevant result below a display cutoff. | Recall, reciprocal rank and discounted gain. |
| [P008 · Approval lifecycle](008-approval-lifecycle/README.md) | Attempt a cross-tenant action and retry twice. | A scoped denial followed by one successful consumption. |
| [P009 · Algorithm design](009-algorithm-design/README.md) | Route through a cheaper relay and reject invalid costs. | Shortest path cost, reachability and weight constraints. |
| [P010 · SQLite isolation](010-sqlite-isolation/README.md) | Protect the last unit with a version and quantity predicate. | Stale requests and an empty reservation. |
| [P011 · Usage pricing](011-usage-pricing/README.md) | Reprice a corrected meter reading. | A ten-unit refund and the cost of resetting tiers. |
| [P012 · Reliability models](012-reliability-models/README.md) | Vary the number of slow replicas. | Quorum latency compared with waiting for all replies. |
| [P013 · Engineering workshop](013-engineering-workshop/README.md) | Resolve required assignments and electives. | A complete catalog with no missing required IDs. |

## Workshop paths

Workshop IDs are independent of project directory numbers. From the repository root, run `python -m lessons.workshop 020` to check whether four competing callers can consume the same approval.

| Topic | Guide | Try this ID |
|---|---|---|
| Retrieval | [Lexical search, ranking and evaluation](006-retrieval-ranking/README.md) | `007` · approximate search |
| Security | [Approval lifecycle](008-approval-lifecycle/README.md) | `020` · one-time consumption |
| Algorithms | [Routing, range queries and caching](009-algorithm-design/README.md) | `021` · cache pressure |
| Databases | [SQLite isolation and rollback](010-sqlite-isolation/README.md) | `026` · savepoints |
| Product engineering | [Usage pricing](011-usage-pricing/README.md) | `029` · late corrections |
| Reliability | [Availability and latency](012-reliability-models/README.md) | `036` · quorum latency |

The [full catalog](013-engineering-workshop/README.md) includes all twelve subjects, the required exercise assignments and reproduction commands.

## Updating bookmarks

The first four project paths stayed in place. The former topic folders now appear in the [project table](#project-guides) under these codes.

| Former directory | Project | Former directory | Project | Former directory | Project |
|---|---|---|---|---|---|
| `retrieval-primitives` | P005 | `approvals` | P008 | `rating` | P011 |
| `retrieval` | P006 | `algorithms` | P009 | `reliability` | P012 |
| `retrieval-evaluation` | P007 | `persistence` | P010 | `workshop` | P013 |

Workshop commands and exercise numbers remain stable. For example, `python -m lessons P007` checks the evaluation guide and `python -m lessons.workshop 007` checks candidate recall.

## Related systems and evidence

These two specialist repositories are **reference cases**, not additional copies of the portfolio lessons. The portfolio owns the learning path and its cross-project compatibility checks; each specialist repository owns its domain implementation, tests, ADRs and development history.

| Source case | Portfolio learning path | Reused implementation and evidence | Engineering decision / limit |
|---|---|---|---|
| [Enterprise Resource Allocation Architecture](https://github.com/shai-ar/enterprise-resource-allocation-architecture) — booking retries | **M04 · Database engineering** and [P001 concurrent transactions](001-concurrent-transactions/README.md) | [Booking model](https://github.com/shai-ar/enterprise-resource-allocation-architecture/blob/main/booking.py), [transaction case study](../docs/resource-allocation.md), [pinned cross-project checks](../scripts/check_case_studies.py) | Atomic inventory decrement plus reservation; tenant-scoped idempotency key and conflicting-retry rejection. Caller-supplied tenant identity is not authentication. |
| [Enterprise Resource Allocation Architecture](https://github.com/shai-ar/enterprise-resource-allocation-architecture) — expiring holds | **M10 · System architecture**, [P002 event/recovery thinking](002-event-contract/README.md) and [approval lifecycle](008-approval-lifecycle/README.md) | [Hold model](https://github.com/shai-ar/enterprise-resource-allocation-architecture/blob/main/holds.py), [hold state machine](https://github.com/shai-ar/enterprise-resource-allocation-architecture/blob/main/docs/holds.md), [allocation decision guide](../docs/resource-allocation.md) | Expiry releases inventory once; replays must not extend a live hold. Booking and holds are separate databases, so a hold-to-booking confirmation is **not atomic**. |
| [Vulnerability Management](https://github.com/shai-ar/vulnerability-management) — finding identity and remediation | **M07 · Data engineering**, **M09 · Security engineering** and [security case studies](../docs/security-cases.md) | [Original finding model](https://github.com/shai-ar/vulnerability-management/blob/main/findings.py), shared portfolio [findings API](../lab/findings.py), [fixture and lifecycle tests](../tests/test_findings.py) | Asset/rule/location fingerprints and highest-severity deduplication support deterministic triage. Closure requires trusted verification input; the pure functions do not verify its provenance or operate a persistent ticket workflow. |

**Avoiding redundant implementations.** Build new allocation logic in the allocation repository and scanner ingestion/remediation extensions in the vulnerability repository. Reuse `lab.findings` for portfolio exercises rather than copying the original normalizer; `normalize_assets` preserves the asset/rule/location contract. The resource allocation and hold models are *not* imported as a production service or combined into one transaction. [M10 allocation architecture](../docs/resource-allocation.md) and [M09 finding triage](../docs/security-cases.md) remain the canonical detailed explanations, including pinned upstream revisions and known limitations.

**Reproduce and interpret evidence.** With Python 3.11+ and sibling source repositories cloned as described in [the resource allocation guide](../docs/resource-allocation.md#reproduce-the-checks), run `python scripts/check_case_studies.py` from the portfolio root. It tests booking replay/tenant keys, hold expiry and fixture-based finding compatibility against pinned commits. Separately run `python -m unittest discover -s tests -p test_findings.py -v` for the shared findings lifecycle. These are bounded synthetic checks; they do not prove authenticated tenancy, production vulnerability remediation, or an end-to-end resource allocation workflow. Review the [engineering tradeoff matrix](../docs/engineering-approach.md) before extending either system.
