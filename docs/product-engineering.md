# Product engineering case study: cloud-native usage billing

Independent synthetic telecommunications product; not Oracle BRM source or a vendor deployment.

## Product discovery
Users: billing operations, finance, customer care and platform engineering. Problem: duplicate usage events, incorrect tariffs and delayed reconciliation. MVP: deterministic tier rating, idempotent event ingestion, ledger posting and reconciliation. Non-goals: tax jurisdiction engine, real subscriber data and production charging.

## Architecture
Usage mediation -> durable event queue -> versioned rating service -> charging ledger -> invoice generation -> payment reconciliation. Store immutable event IDs and tariff versions; use transactional outbox and idempotent consumers. Separate online charging latency from offline billing throughput. Current rating and ledger modules are separate prototypes, not an integrated charging service.

## Azure and OCI design alternatives
Azure: Entra ID and managed identities, virtual networks/private endpoints, Service Bus, AKS or Container Apps, PostgreSQL, Key Vault and Monitor. OCI: IAM policies and compartments, VCN/private subnets, Streaming or Queue, OKE, managed database, Vault and Logging. Choose based on workload, region, operational skills and measured cost; avoid assuming feature parity. No cloud resources provisioned.

## Architecture decisions
ADR-001 integer minor units over floating point for deterministic monetary calculations. ADR-002 at-least-once delivery with deduplication rather than unsupported exactly-once claims. ADR-003 managed identities over static cloud credentials. ADR-004 multi-zone deployment before cross-region failover; validate recovery objectives against business requirements.

## Resilience research
Hypothesis: after two downstream failures, the simulated breaker rejects requests until cooldown and then recovers on success. Run tests/test_product.py via unittest discovery. Next experiments: queue lag, duplicate delivery, database failover and regional outage in disposable environments. Define blast radius, abort criteria, baseline and recovery metrics before injection. No Gremlin execution or measured production SLO claimed.

## Delivery governance
Initiation: charter, sponsor, stakeholders and success metrics. Planning: backlog, dependency map, risk register, estimates and acceptance criteria. Execution: small increments, CI, security review, demos and decision log. Agile: prioritize rating correctness and reconciliation before optional features. Closure: acceptance evidence, retrospective and operational handover.

## Research plan
Compare rating throughput under tariff complexity; measure p95/p99 and memory, publish environment and raw samples. Compare cloud costs using documented assumptions. Evaluate duplicate-event and recovery invariants. No benchmark results yet.

## Risk register
Incorrect tariff: versioned contracts and boundary tests. Duplicate charge: durable idempotency and reconciliation. Credential exposure: managed identity and secret scanning. Outage: bounded retries and recovery drills. Scope creep: explicit MVP and change control.
