# P004 · Project constitution

**Purpose.** An agent may suggest a search. The scheduler retains the authority to approve spending. A model response alone cannot authorize an external effect.

| Principle | Review question | Evidence |
|---|---|---|
| Least authority | Can input choose a parent, price, permission or policy? | REQ-01 and REQ-02 |
| One accounting owner | Is there exactly one path that debits capacity? | Existing Budget transaction and BUD-04 |
| Stable identity | Can equivalent requests create two grants? | REQ-05 and restart test |
| Explicit failure | Can a malformed proposal or storage error look successful? | Invalid input tests and BUD rollback test |
| Reproducibility | Can a reviewer replay the same ordered decisions offline? | Versioned examples and verification report |

Use Python 3.11+, the standard library, SQLite, unittest and synthetic data. Keep runtime policy independent of example answers. Preserve the existing budget API and published lesson IDs. Review changes to costs, identities, decision precedence and storage semantics as contract changes. Document the rejected alternative, migration impact and rollback before promotion.

## Contributor and agent instructions

**Always** read the requirement and its task first. Propose a failing example, change only the relevant layer, run the focused gate and report discrepancies with their requirement IDs.

**Ask first** before adding dependencies, changing the trust boundary, relaxing a limit or altering an accepted outcome. A human product reviewer decides policy. A technical reviewer checks invariants and recovery.

**Never** use live credentials, send real searches, accept a price supplied by a model, edit expected results merely to make tests pass or claim approval from a passing build.

For a small team, separate the roles by review pass. A spec author writes examples, an implementer works against them and a verifier independently derives counterexamples. Review the diff between passes. These are review instructions, not proof of human sign-off or runtime isolation.
