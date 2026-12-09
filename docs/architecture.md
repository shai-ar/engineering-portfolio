# Architecture and trade-offs

## Current boundary
Local Python library, SQLite persistence, no network listener. Synthetic inputs only. No production deployment.

## Evolution
- Routing: Dijkstra baseline; use A* with admissible heuristic for geographic point-to-point routing. Partition graphs only after profiling.
- Ledger: atomic two-entry transfers, integer minor units, parameterized SQL, idempotency conflict detection. No overdraft rules, authentication, reconciliation or currency conversion. SQLite serializes writers; migrate to PostgreSQL with transaction isolation and an outbox before distributed consumers.
- Retrieval: BM25 tenant-filtered baseline. Caller must derive tenant from authenticated identity. Add indexed retrieval, quotas, document ACLs, hybrid vector retrieval and citation evaluation before exposing a service. Treat retrieved content as untrusted.

## Threat model
Untrusted identifiers, cross-tenant access, resource exhaustion, replay, compromised dependencies. Current controls are input validation, parameterized queries, tenant filtering and idempotency. Authentication, authorization, audit logging, rate limits and secrets management remain future work.

## Reliability and performance
Measure throughput and p50/p95/p99 latency with representative workloads; test concurrent transfers, crash recovery, disk exhaustion and duplicate delivery. No measured SLOs yet.
