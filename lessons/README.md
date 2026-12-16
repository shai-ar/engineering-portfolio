# Independent engineering lessons

[Engineering workshop](workshop/README.md) · [Retrieval contracts](retrieval/README.md) · [Integrated acceptance](../docs/integrated-acceptance.md)

| Lesson | Discipline | Implementation |
|---|---|---|
| [001 — Concurrent transactions and idempotency](001-concurrent-transactions/README.md) | Database engineering | Python / SQLite |
| [002 — Versioned event contracts and durable replay](002-event-contract/README.md) | Enterprise integration / data engineering | Python / SQLite; [merged baseline](https://github.com/shai-ar/engineering-portfolio/pull/6) |


### Network resilience extension

[HTTP replica disconnection and state repair](003-distributed-resilience/network-replication.md) — loopback transport, bounded input validation, state transfer and circuit-breaker recovery tests. Merged in [PR #12](https://github.com/shai-ar/engineering-portfolio/pull/12). The experiment covers loopback transport. It does not establish consensus or production readiness.

## Enterprise resilience architecture

[Architecture, reproduction and acceptance register](003-distributed-resilience/architecture.md). Includes merged transactional, network, persistent replica and saga experiments; pending extensions are explicitly tracked.
