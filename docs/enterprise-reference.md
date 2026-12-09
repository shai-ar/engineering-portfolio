# Integrated enterprise reference: order-to-cash

Run from the repository root: `python -m lab.enterprise` and `python -m unittest discover -s tests -v`.

```mermaid
flowchart LR
 A[Trusted tenant context] --> B[Canonical event validation]
 B --> C[Atomic order and outbox]
 C --> D[Bounded local worker]
 D --> E[Balanced postings]
 E --> F[Read-only investigation policy]
 F --> G[Reconciliation evidence]
 D -->|Failure rollback| C
```

The example reuses event validation, bulkhead, retry planning, error-budget arithmetic and the existing AI tool policy. It implements tenant-scoped atomic outbox and posting transactions in a shared SQLite database rather than composing independent databases without atomicity. The demo injects a failure, rolls back postings, retries once and reports reconciliation. Retry delays are illustrative, not slept; SLO arithmetic uses synthetic inputs. The investigation is deterministic, not a live agent or model. No external actions or deployment are authorized.

Trust boundary: principal is supplied by trusted application code, not authenticated HTTP. No broker, distributed transaction, real payment, cryptographic evidence, live SDK, concurrent load benchmark or production audit trail. The local worker uses one connection; do not share it across threads. The aggregate reconciliation checks count and net balance, not complete per-order financial correctness. Existing broader issues remain open.
