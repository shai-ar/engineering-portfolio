# Governing a model-assisted change

[P004 · Shared research budget](README.md) · [Constitution](constitution.md) · [Plan](plan.md) · [Requirements](requirements.json) · [Tasks](tasks.json)

[Eight-module SDD field guide](field-guide.md) · [GitHub Spec Kit, OpenSpec, MySpec and Kiro compared](tooling.md)

A team wants an agent to propose searches. The budget service already accepts a query ID and a cost from a trusted scheduler. Wiring model output directly into that interface would give the model control of the price. This extension narrows the interface before a single credit can move.

## Run the five stages

| Stage | Artifact | Decision to review |
|---|---|---|
| Specify | [Requirements and 15 examples](requirements.json) | Can each outcome be observed without choosing a storage engine? |
| Plan | [Architecture and clarification record](plan.md) | Who supplies identity, permission, prices and policy? |
| Tasks | [Five work items](tasks.json) | Can each task be reviewed against a named requirement and test? |
| Implement | [Proposal adapter](../../lab/research_proposals.py) | Does it reuse [authorization](../../lab/ai_security.py) and [accounting](../../lab/research_budget.py)? |
| Verify | [Delivery gate](../../scripts/verify_research_spec.py) · [Mutation tests](../../tests/test_spec_gate.py) | Does changing an expected debit or swapping two test mappings stop delivery? |

The product requirement describes the outcome. An event-driven requirement in the Easy Approach to Requirements Syntax (EARS) narrows the trigger and response. For example, **when a granted query is replayed with equivalent JSON, the scheduler shall return duplicate without authorizing another dispatch**. The JSON separates the trigger and obligation into `when` and `shall`. The examples give those words executable meaning.

Each example is an ordered tuple of proposal text, trusted permission flag, expected decision and expected debit. A requirement starts with five credits under policy 2. Steps within it share state. The permission flag is test setup. It is never read from the proposal.

## Try a decision

Run from the portfolio root with Python 3.11+ and SQLite. No API key, model or external integration is required.

```sh
python -m scripts.verify_research_spec
python -m scripts.deliver_budget
```

The first command writes a JSON report to standard output. Redirect it to a file outside the repository to compare revisions. The second runs the existing budget acceptance checks and staged rollback rehearsal.

For REQ-05, predict the balance after each message.

| Proposal | Decision | Credits left |
|---|---|---:|
| `{"query":"index"}` | granted | 3 |
| `{ "query" : "index" }` | duplicate | 3 |

Now try to set a price with `{"query":"index","cost":0}`. REQ-01 rejects the extra field even if the caller has permission. This decision occurs before a catalog lookup or ledger mutation.

## What makes the outcome deterministic?

Given a fixed catalog, scope, policy, starting balance and ordered proposal sequence, the observed decision trace should repeat. The model may suggest different queries on different runs. A race can also produce different winners.

The [property test](../../tests/test_research_proposals.py) enumerates 12 distinct orderings of four requests at eight budget sizes. An independent set-based model recomputes expected decisions and the conservation rule after each of 384 steps. The test covers this finite domain. The [threaded tests](../../tests/test_research_budget.py) separately exercise real SQLite contention.

## Investigate a failed release

Run `python -m unittest discover -s tests -p test_spec_gate.py -v`. The tests mutate temporary in-memory copies. One changes the expected cost of an index search from two credits to one. The gate reports `REQ-04 example 1 expected granted/1, observed granted/2`. Follow REQ-04 to T03 in the task list, then compare the pricing decision with the accepted example before changing code.

The [CI workflow](../../.github/workflows/ci.yml) runs the full regression suite, proposal gate and rollout rehearsal. The gate rejects open questions, missing or placeholder obligations, unmapped requirements, missing implementation files, mismatched test annotations and contradictory examples. The report includes input hashes, task mappings, decisions and remaining balances. It omits raw prompts. Hashes identify inputs for comparison. They do not authenticate a release or prove that prose and code agree.

**Human review remains essential.** A passing suite can still encode a mistaken product decision. Challenge a proposal before accepting its expected answers. Record clarifications in the plan, update the versioned examples and task map together, reproduce the discrepancy, then review the smallest implementation change. The gate checks this project's declared inventory. A new requirement needs an explicit inventory update. Repository branch protection and production approvals are separate controls.

## Adoption experiment

1. **Pilot** on one bounded decision. Capture a baseline from comparable changes before adopting the workflow.
2. **Compare** matched changes over the same observation period. Count reopened requirements, review hours, escaped defects and time from accepted intent to a passing release.
3. **Expand** only after reviewing defects and operating costs with the team. Retain a smaller specification for low-risk changes.

| Measure | Calculation | Interpretation |
|---|---|---|
| Clarification rate | Changes requiring clarification after implementation starts / changes reviewed | Separate avoidable ambiguity from genuine scope changes. |
| Delivery time | Median elapsed hours from accepted intent to release candidate | Track time spent writing and reviewing the spec too. |
| Escaped defects | Confirmed post-release defects per deployed change | Use the same observation window and severity definition. |
| Net value | Estimated rework cost avoided minus additional writing, review and tooling costs | Report assumptions and uncertainty. If added costs are positive, divide net value by them for ROI. |

This repository supplies reproducible correctness evidence. It has no organizational productivity baseline, so no return on investment is claimed.

## Practice and review

- A model proposes a valid search with a fabricated scope. Which layer rejects it? **The decoder** rejects the additional field. Only the scheduler can supply scopes.
- Can a change pass when the named test still exists but now points to a different requirement? **No.** Test annotations and the task mapping must agree.
- Can a run with different winners still be correct? **Yes.** Concurrent authorization must conserve credits. Winner identity depends on ordering.

Conceptual reference — [Spec-Driven Development: Designing Deterministic AI Systems](https://www.udemy.com/course/spec-driven-development-designing-deterministic-ai-systems/). The workflow and governance topics informed this original offline example. The implementation uses native Python tools.
