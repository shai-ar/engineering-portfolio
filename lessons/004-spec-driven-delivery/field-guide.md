# Spec-driven development in eight modules

[P004 · Delivery case](README.md) · [Compare tools and formats](tooling.md) · [Run the change](governance.md)

A search worker loses its connection just after the scheduler authorizes a request. It retries with different JSON formatting. **Should the second request cost another two credits?** Follow that question from product intent to a restart test, a review screen and a rollback drill.

Use Python 3.11+ with SQLite from the repository root. The optional second implementation uses Node.js. The first command checks the contract and runs its tests. The second writes disposable views to a new directory. Choose a fresh path for each export.

```sh
python -m scripts.verify_research_spec
python -m scripts.export_sdd ../p004-review
```

Open `../p004-review/review.html` locally and expand **REQ-05**. Keep the two rows visible as you work through the modules.

## 01 · Foundations and scope

A prototype can get a convincing result by asking a model to “avoid duplicate charges.” One developer might compare request bytes. Another might compare decoded query IDs. Both approaches pass a demonstration with identical input. They disagree when a client reformats JSON.

| Practice | What it contributes to this decision |
|---|---|
| Software development lifecycle (SDLC) | Places requirements, design, delivery and operational feedback in one process. |
| Product requirements document (PRD) | Establishes why operators need retries to preserve scarce credits. |
| Behavior-driven development (BDD) | Uses a concrete example to agree on the meaning of “same search.” |
| Test-driven development (TDD) | Makes the retry fail first, then guides implementation and refactoring. |
| Spec-driven development (SDD) | Keeps the decision, examples, plan, tasks and verification connected as policy changes. |

Choose the lifetime of the specification. **Spec-first** starts with a written agreement. **Spec-anchored** keeps that agreement current alongside the code. **Spec-as-source** makes the specification the primary input for regeneration. P004 uses the second approach. The team owns the contract and maintains the implementation by hand.

**Exercise** — Compare `{"query":"index"}`, `{ "query" : "index" }` and `{"query":"Index"}`. Under the [identity rule](plan.md), only the first two share a catalog ID. A change to that rule warrants product review because it changes who pays. A spelling fix in a caption can use a small diff and a focused check.

## 02 · Specify → Plan → Tasks → Implement → Verify

Follow a single decision across five artifacts. Read each row before opening the next one.

| Stage | Work product | Review question |
|---|---|---|
| Specify | [REQ-05](requirements.json) | With five credits, can an authorized retry leave three credits and permit zero additional dispatches? |
| Plan | [Trust boundary and clarification record](plan.md) | Can the scheduler decode identity once and reuse the durable grant ledger? |
| Tasks | [T04](tasks.json) | Can a reviewer verify replay across restart independently of pricing changes? |
| Implement | [Proposal adapter](../../lab/research_proposals.py) | Does only the decoded ID reach the trusted accounting path? |
| Verify | [Restart test](../../tests/test_research_proposals.py) | Does a Unicode escape spelling of the same ID still produce a duplicate after reopening storage? |

**Exercise** — Trace the four-credit limit change in [the failing revision](README.md#3--deliver-a-change-through-a-failing-example). Record the first divergent decision before reading later balances. Correct the ambiguous request “limit every search” to “limit **new grants** during the pilot.” Feed that distinction back into the change request and test both a prior grant and a new request.

## 03 · Governance and review boundaries

Keep shared rules in the [project constitution and agent instructions](constitution.md). Record feature-specific prices and clarification decisions in the [plan](plan.md). This keeps the budget policy out of unrelated development instructions.

| Boundary | Instruction for a coding agent | Human checkpoint |
|---|---|---|
| Always do | Read the assigned requirement, reproduce a failing example, preserve the Python and SQLite interfaces, report the smallest relevant diff. | An engineer checks the affected layer and test. |
| Ask first | Stop on a proposed identity change, extra dependency, new data sink or relaxed spending limit. | The relevant product or architecture owner records a decision. |
| Never do | Trust a proposal’s price, export private inputs, send a live search or rewrite a failing expectation to fit the code. | Reject the change and preserve the failure evidence. |

**Exercise** — A proposed optimization caches grants in each worker. Ask what happens after restart and with two workers. Reject the cache as an authority. A read optimization still needs a consistency rule and a recovery test. The [JavaScript reference](replay.mjs) is confined to verification and has no production authority.

## 04 · Executable intent and interface design

Use the event-driven pattern from Easy Approach to Requirements Syntax (EARS).

> **When** a granted query is replayed with equivalent JSON, **the scheduler shall** return duplicate without authorizing another dispatch.

The words need a definition of equivalence, a starting state and measurable observations. Record unresolved questions in `open_questions`. The [gate](../../scripts/verify_research_spec.py) stops until they are resolved. It checks structure, task coverage and example outcomes. A human must still decide whether the wording matches the intended policy.

| Review screen state | Expected rendering | Acceptance check |
|---|---|---|
| Summary | Six requirement controls and 15 checked decisions | Tab reaches each control in requirement order. |
| REQ-05 expanded | Step 1 grants, step 2 returns duplicate, both rows show three credits left | Enter opens the table. Space collapses it without moving focus. |
| Verification failed | No new report | Stop on the diagnostic and keep any older export separate. |

**Design handoff** — Use the [generated screen](../../scripts/export_sdd.py) as a working mockup. For a Figma handoff, attach a versioned frame link, map each row above to a component state, and annotate keyboard behavior, narrow widths and data to omit. Compare the rendered result at 320 and 1200 pixels. Keep proposals out of the report. The local exercise needs no design account.

**Exercise** — Describe the two distinct meanings of “duplicate” in this case. A repeated JSON member makes the envelope invalid under REQ-01. A repeated authorized ID produces a zero-debit decision under REQ-05.

## 05 · Tool selection and format translation

[Run the format comparison](tooling.md) using the exported folder. Choose one working method for a team. Keep the other views disposable so that a correction has one place to land.

**Exercise** — Find REQ-05 in the Spec Kit feature, the OpenSpec change, the MySpec requirements and the Kiro requirements. Cover the first example with your hand. Can you tell why example two returns a duplicate? The OpenSpec scenario repeats its precondition because a reviewer may read one scenario in isolation. The other views instruct the reader to replay the sequence in order.

## 06 · Verification and independent review

Derive an invariant from REQ-06. After **every** proposal, remaining credits plus the cost of distinct grants must equal the starting ceiling. The [bounded property test](../../tests/test_research_proposals.py) enumerates 12 orderings, eight ceilings and four steps per ordering. That gives 384 state checks. Its reference model uses a set of grants. SQLite transaction behavior has [separate concurrency tests](../../tests/test_research_budget.py).

```sh
python -m unittest discover -s tests -p test_spec_gate.py -v
python -m unittest discover -s tests -p test_sdd_views.py -v
python -m scripts.deliver_budget
```

**Exercise** — Inspect the mutation that changes the first REQ-04 debit to one. The gate must identify the requirement, step, expected debit and observed two-credit debit. A green mutation test means the gate caught the fault.

For parallel or agent-based work, give each reviewer a narrow assignment and a fresh context. The specification reviewer returns ambiguities and examples. The implementer owns the adapter diff. A verifier derives counterexamples from the contract before reading the patch. A release reviewer reconciles those results with the exact commit and rollback trace. Return discrepancies to the owner of the affected artifact. A human resolves policy disputes.

Use [Regression checks](../../.github/workflows/ci.yml) as the pre-merge gate. Require a passing run for the reviewed revision, an explained contract diff and recorded approval for policy changes. CI runs the checks. Mandatory branch protection and approval enforcement are repository settings.

## 07 · Diagnostics, migration and parity

Two responses can both say `denied` while only one implementation respects the architecture. A lookup before a permission check can expose catalog membership through timing. The [permission test](../../tests/test_research_proposals.py) observes the catalog and ledger during execution. An unauthorized proposal must touch neither. This checks call order in the exercised path without claiming a timing guarantee.

Start with a trusted legacy scheduler. Replay a synthetic copy of its inputs through the adapter using a separate ledger. Compare authorization and balances at each step. During migration keep one live writer. If the outcomes differ, stop promotion and inspect the first disagreement. Reverting policy must preserve grants already made.

```sh
python -m scripts.check_budget_parity
```

The [Python comparison](../../scripts/check_budget_parity.py) gives the [JavaScript model](replay.mjs) only inputs from [BUD-05](change-001.json). Both implementations must independently match all six decisions and balances. Expected balances are **7, 7, 7, 3, 3, 0**. Step two protects a prior five-credit grant. Step three refuses a new one. The rollback restores policy 1 and retains the debits.

**Exercise** — The parity test raises the reference cap to five. Diagnose step three from the mismatch. A matching final balance alone would miss differences in who received authorization. For runtime review, correlate the requirement, step, decision and balance with the revision. Alert on any second debit or any dispatch without a new grant. Dispatch monitoring requires instrumentation in the calling system.

This comparison covers behavior on one rollout. The in-memory model cannot demonstrate restart safety or equal performance. For a performance study, give both variants equivalent storage and durability, replay identical workloads at fixed concurrency, separate warm-up and process startup, and compare throughput and p95 latency against a budget agreed before measurement.

## 08 · Adoption and return on investment

Start with a bounded policy change. Select similar changes by risk, team and review size before expanding the pilot. Record time spent clarifying, implementing, reviewing and repairing. Include the same post-release observation window for both groups.

| Public example | Opened → merged, UTC | Elapsed |
|---|---|---|
| [Budget delivery case, PR 69](https://github.com/shai-ar/engineering-portfolio/pull/69) | 16 Dec 2026, 23:44:42 → 23:51:37 | 6m 55s |
| [Proposal governance, PR 71](https://github.com/shai-ar/engineering-portfolio/pull/71) | 17 Dec 2026, 00:01:14 → 00:03:34 | 2m 20s |

Both changes used specifications. These timestamps measure the pull request window only. They exclude work before opening and cannot establish a productivity gain.

**Exercise** — Suppose a team spends 30 additional minutes per change on specification and review, at 60 cost units per hour. Tools add five units. Avoiding 45 minutes of rework saves 45 units. The illustrative net value is 10 units and ROI is 10 / 35, about 29%. Break-even is 35 minutes of avoided work. At 20 minutes saved, the change loses 15 units.

Track median lead time, escaped defects per release, disagreements across identical replays, duplicate debits and total cost per accepted change. Pause on a safety regression even if delivery accelerates. Expand to a second team only after reviewing comparable outcomes and operating costs. See the [measurement plan](governance.md#adoption-experiment).

## Further reading

Konrad Piechna’s [Allegro Tech field report, 8 June 2026](https://blog.allegro.tech/2026/06/spec-driven-development-best-practices.html) ([article source](https://github.com/allegro/blog/blob/c29664091a29ee26c22ae2e24a3bea75ab1c63d5/_posts/2026-06-08-spec-driven-development-best-practices.md)) uses a shopping cart to explore the cost of specification, separate product and technical decisions, and review across iterations. P004 applies those ideas to a different risk. A lost reply can produce a second debit, so the acceptance example survives changes to the implementation and the tooling.
