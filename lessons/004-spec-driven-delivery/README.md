# P004 · Spec-driven software delivery

[Engineering lessons](../README.md) · [Enterprise case 075](../../docs/cases/knowledge.md#case-075) · [Implementation](../../lab/research_budget.py) · [Acceptance tests](../../tests/test_research_budget.py)

## Can a retry bypass the specification?

REQ-05 covers an authorized retry. Change only the formatting, then remove permission and observe whether replay discloses an earlier decision. Run `python -m lessons P004` from the portfolio root.

```pycon
>>> from pathlib import Path
>>> from tempfile import TemporaryDirectory
>>> from lab.research_budget import Budget
>>> from lab.research_proposals import propose
>>> scope = frozenset({"search:read"})
>>> with TemporaryDirectory() as tmp:
...     budget = Budget(Path(tmp) / "pilot.db", "parent", 5, policy=2)
...     propose('{"query":"index"}', scope, budget)
...     propose('{ "query" : "index" }', scope, budget)
...     propose('{"query":"index"}', frozenset(), budget)
...     budget.remaining()
'granted'
'duplicate'
'denied'
3
```

REQ-02 checks permission before lookup. Without that boundary a retry could disclose a prior grant. Only the first decision authorizes dispatch. The [full contract](requirements.json) also covers invalid input and competing proposals.

[Eight-module SDD field guide](field-guide.md) · [GitHub Spec Kit, OpenSpec, MySpec and Kiro compared](tooling.md)

## Apply the workflow to a testing platform

[ASSET](../../platforms/asset/README.md) applies the same delivery stages to product assurance. Trace [A02](../../platforms/asset/specs/001-product-assurance/spec.md) from the requirement to a [counterexample](../../platforms/asset/test/contracts.test.mjs) where HTTP 200 carries an application error.

## Start with the specification

[Follow the five-stage development workflow](governance.md) from measurable requirements to a verified release candidate. A new proposal adapter lets a model suggest a search while the scheduler controls authority and cost.

```sh
python -m scripts.verify_research_spec
```

[Project constitution and agent instructions](constitution.md) · [Requirements](requirements.json) · [Architecture plan](plan.md) · [Task map](tasks.json)

## Can eight research workers safely share ten credits?

A planning agent delegates searches to parallel workers. A check on each individual call allows eight three-credit calls to pass, even though together they cost 24. A trusted scheduler must decide whether to authorize each search against one parent budget.

Run the complete local delivery rehearsal from the repository root with Python 3.11+ and SQLite.

```sh
python -m scripts.deliver_budget
```

The command runs acceptance checks, opens a temporary pilot database, exercises a policy change and restores the original policy. A mismatch stops the rehearsal with a nonzero exit code. The run uses synthetic credits, calls no model and makes no live deployment.

## 1 · Define the decision before writing code

The product owner wants partial results when a budget runs out. The scheduler supplies a stable parent ID, a canonical query ID and the maximum cost in whole credits. Workers can propose searches. Only a new `granted` decision authorizes dispatch.

**Conservation rule** — For each parent, remaining credits plus the sum of unique grants must equal the original ceiling. A repeated query cannot spend twice. The budget tracks authorization, not actual provider billing.

The [version 1 specification](spec.json) records expected observations as data. Each scenario starts with a fresh parent. Read the examples before looking at the implementation.

| Requirement | Acceptance decision | Executable evidence |
|---|---|---|
| BUD-01 | Admit an exact fit. Decline the next request. | `test_examples` |
| BUD-02 | Replaying a query returns duplicate. Changing its cost returns conflict, even at zero balance. | `test_examples`, `test_concurrent_replay` |
| BUD-03 | A denial consumes neither budget nor query ID. | `test_examples` |
| BUD-04 | Eight distinct concurrent requests costing three each yield three grants, five denials and one credit left. | `test_parallel_children` |
| BUD-05 | During the pilot, cap each new grant at four credits. Preserve earlier decisions through rollback. | [Change request](change-001.json), `test_policy_rollout_and_rollback` |

## 2 · Review the architecture

```mermaid
flowchart LR
    W[Worker proposals] --> S[Trusted scheduler]
    S --> T[SQLite write transaction]
    T --> Q{Prior grant?}
    Q -->|Yes| R[Duplicate or conflict]
    Q -->|No| L[Check cap and debit conditionally]
    L -->|No capacity or over limit| D[Return partial results]
    L -->|Capacity| G[Record grant and commit]
    G --> A[Permit one dispatch]
```

A unique parent and query pair identifies each grant. SQLite serializes writers before the lookup. The conditional debit and grant insert commit together. An injected insert failure verifies rollback. A process-local counter would lose state on restart. SQLite also serializes independent parents, so measure contention before choosing this design for many writers.

Identity, query canonicalization, cost estimates and policy selection are trusted inputs. Two paraphrases with different IDs remain distinct. A crash after commit can leave an unused grant. Reliable external dispatch would require a durable outbox and an idempotent downstream consumer. Authentication, search execution and settlement are outside this model.

## 3 · Deliver a change through a failing example

Version 1 passed the original four requirements. A new request limits pilot queries to four credits. Review [BUD-05](change-001.json) before changing the implementation. A five-credit query must now be declined even when seven credits remain. An already authorized query still returns duplicate.

| Revision | What the developer learned |
|---|---|
| [Initial contract](https://github.com/shai-ar/engineering-portfolio/commit/8a0fbc822a08710bd3aea6d714ce42d565bbf151) | The acceptance runner existed before the budget module. Import failed. |
| [Version 1](https://github.com/shai-ar/engineering-portfolio/commit/a51dc50ab8c090e06e348e339b7dfb64e2b06bb2) | Six tests passed, including concurrent consumption and storage rollback. |
| [Changed contract](https://github.com/shai-ar/engineering-portfolio/commit/1c4f8b6688364d5c84425bc16569e8799a835583) | Version 1 returned granted where the new example expected over_limit. Later balances diverged. |

Reproduce the behavioral failure in a separate checkout. The second command should fail on the old policy. Return to the current checkout and run the rehearsal to see the corrected behavior.

```sh
git worktree add --detach ../budget-before-policy 1c4f8b6688364d5c84425bc16569e8799a835583
(cd ../budget-before-policy && python -m unittest discover -s tests -p test_research_budget.py -k rollout)
python -m scripts.deliver_budget
```

## 4 · Release, observe and roll back

The scheduler selects version 2 for one synthetic parent. Other callers default to version 1. Each step opens the same ledger again. Rollback changes the selected policy without restoring an old database snapshot.

| Phase | Request | Expected result | Balance |
|---|---|---|---:|
| Baseline | Prior query costs 5 | granted | 7 |
| Pilot | Retry prior query | duplicate | 7 |
| Pilot | New query costs 5 | over_limit | 7 |
| Pilot | New query costs 4 | granted | 3 |
| Rollback | Retry the declined five-credit query | exhausted | 3 |
| Rollback | Final query costs 3 | granted | 0 |

Stop promotion on a duplicate dispatch, a balance mismatch or an unknown policy. In a deployed service, track decision counts by version, lock wait time and unfulfilled grants. A reviewer must decide whether partial results are acceptable. This rehearsal verifies control behavior, not readiness for production traffic.

## 5 · Practice the next change

Suppose a reviewer proposes a stricter two-credit cap. First specify what happens to a four-credit grant made before the change. Add an exact-fit example and a failing replay example, then introduce a new policy version. Keep the prior versions runnable. Ask a coding assistant to suggest edge cases separately from the implementation. A human reviewer should challenge the examples and expected balances before approving a change.
