# Engineering approach and decision matrix

The lab uses small executable reference implementations, explicit invariants, synthetic data, negative tests and incremental CI. Design documents are not deployment evidence.

| Domain | Implemented baseline | Alternatives and next experiments |
|---|---|---|
| Algorithms | Dijkstra, Fenwick, LRU | A*, Bellman-Ford, segment trees, LFU; compare complexity and measured workload |
| Transactions | SQLite atomic ledger | PostgreSQL serializable transactions, optimistic concurrency, outbox, saga; test crash recovery |
| Retrieval | Tenant-filtered BM25 | Dense embeddings, hybrid retrieval, reranking; measure recall and tenant leakage |
| Integration | Canonical order mapping | Contract-first REST, AsyncAPI, CDC, MuleSoft API-led, Boomi orchestration; verify schema evolution |
| Data | Local transactional records | Batch ETL, streaming, lakehouse, lineage, data contracts, quality checks; test late arrivals |
| Reliability | Circuit breaker | Bulkheads, retry budgets, jitter, load shedding, chaos experiments; measure recovery |
| Security | Object authorization, findings, approvals | ASVS verification, SAST, DAST, SCA, secret scanning, SBOM, signed artifacts; validate negative cases |
| AI | Deterministic orchestration and separate MCP lab | Live models, supervisor agents, durable workflows, evaluations, prompt injection tests; distinguish mocked from live |
| Cloud | Architecture research | Managed queues, containers, Kubernetes, serverless, Azure/OCI; compare cost, tenancy and operational burden |

## Delivery process

1. Define business problem, constraints, abuse cases and acceptance criteria.
2. Record architecture decision and alternatives; prefer the smallest testable design.
3. Implement contracts and invariants; use synthetic fixtures.
4. Test happy paths, failures, isolation and replay.
5. Run regression and security gates; record exact commit and CI evidence.
6. Document limitations, operational risks and migration path.

## Security scope

Static analysis and dependency audits are useful gates, not proof of security. Threat modeling, manual review, authenticated DAST, infrastructure scanning and production monitoring require additional environments and authorization. Never commit secrets or employer data.

References: [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/), [NIST SSDF](https://csrc.nist.gov/projects/ssdf), [GitHub Actions security](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions).
