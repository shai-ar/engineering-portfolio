# Independent engineering lessons

| Lesson | Discipline | Implementation |
|---|---|---|
| [001 — Concurrent transactions and idempotency](001-concurrent-transactions/README.md) | Database engineering | Python / SQLite |
| [002 — Versioned event contracts and durable replay](002-event-contract/README.md) | Enterprise integration / data engineering | Python / SQLite; [under review](https://github.com/shai-ar/engineering-portfolio/pull/6) |


### Network resilience extension

[HTTP replica disconnection and state repair](003-distributed-resilience/network-replication.md) — loopback transport, bounded input validation, state transfer and circuit-breaker recovery tests. Review: [PR #12](https://github.com/shai-ar/engineering-portfolio/pull/12). CI and merge pending; not a consensus or production deployment claim.

## Enterprise resilience architecture

[Architecture, reproduction and acceptance register](003-distributed-resilience/architecture.md). Includes merged transactional, network, persistent replica and saga experiments; pending extensions are explicitly tracked.
