# Architecture plan · From proposal to permission

[Constitution](constitution.md) · [Requirements](requirements.json) · [Tasks](tasks.json)

## Clarification record

| Ambiguous request | Decision for this pilot | Consequence |
|---|---|---|
| “Same search” | Exact, case-sensitive catalog ID after JSON decoding | Whitespace outside the JSON value is irrelevant. No fuzzy matching or synonym inference. |
| “Safe input” | One UTF-8 JSON text of at most 1,024 bytes with exactly one member named `query`. Its value is a nonblank string up to 128 characters. Reject duplicate members and invalid Unicode. | An extra price, tool or run ID invalidates the entire proposal. |
| “Allowed” | The trusted caller supplies a frozen set of scopes. Require `search:read` before checking membership. | Unknown IDs are indistinguishable from known IDs for unauthorized callers. |
| “Cost” | Prices in credits are index 2, review 3, review-extra 3 and expand 5. | The rehearsal uses a fresh five-credit parent per requirement and policy 2, which caps new grants at four. |
| “Deterministic” | Fix catalog revision, initial ledger, scope, policy and input order. | Under contention, different requests may win. The ceiling must hold in every ordering. |

## Components and trust

```mermaid
flowchart LR
    A[Untrusted JSON] --> B[Strict decoder]
    B --> C[Existing search policy]
    S[Scheduler scopes] --> C
    C --> D[Exact catalog lookup]
    D --> E[Budget transaction]
    E --> F[Decision only]
```

The adapter reuses the [tool policy](../../lab/ai_security.py) and [budget ledger](../../lab/research_budget.py). The trusted scheduler binds the parent and policy before accepting a proposal. A valid identifier doubles as the search request ID within the parent. There is no model SDK, network transport or dispatch. On a storage exception the caller must stop. A duplicate decision does not imply the external work finished.

An alternative is to let the model estimate cost. Two equivalent requests could then authorize different amounts. A fixed catalog is narrower and makes accounting reproducible. Supporting arbitrary queries would require a separately reviewed canonicalizer and pricing service.

## Delivery sequence

Review T01 and T02 before connecting T03. T04 checks replay against persisted state. T05 compares the resulting system with a separate in-memory model. The JSON task list binds each task to a named test and implementation file. The release rehearsal restores policy 1 on the same ledger. Reverting the adapter means returning to trusted scheduler inputs only. Never replay an outstanding grant as new work.
