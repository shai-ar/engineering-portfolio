# Engineering Intelligence Lab

AI-assisted personal engineering study portfolio, from algorithms to enterprise systems and AI. Educational prototypes, not production deployments.

## Implemented source (CI verified at commit 7745475)

| Module | Capabilities |
|---|---|
| [Algorithms](lab/algorithms.py) | Dijkstra, Fenwick tree, bounded LRU |
| [Ledger](lab/ledger.py) | SQLite atomic double-entry transfers, idempotency |
| [Retrieval](lab/retrieval.py) | Tenant-scoped BM25 lexical search |
| [Tests](tests/test_lab.py) | Five regression test cases |
| [Architecture](docs/architecture.md) | Threat model, limitations, scale-out decisions |

Python 3.11+, no third-party dependencies. From repository root:

```sh
python -m unittest discover -s tests -v
```

## Enterprise integration and security

- [Canonical order mapping](lab/integration.py) and [integration tests](tests/test_integration.py)
- [MuleSoft and Boomi reference architecture](docs/enterprise-integration.md) (design only; vendor runtimes not deployed)
- [Security policy](SECURITY.md) and [AI-assisted review findings](docs/review-log.md)
- [Successful regression CI run](https://github.com/shai-ar/engineering-portfolio/actions/runs/48203120729)

## Roadmap (not implemented)

Advanced algorithms, storage engines, distributed scheduling, API gateways, event-driven commerce, cloud infrastructure, streaming data, ML, hybrid RAG, MCP agents, transformers and inference engines.

## Quality gates

Correctness, complexity analysis, security, reproducibility, measured latency and throughput, failure recovery and architecture decisions. No production or performance claims without evidence.

## Engineering disciplines and applied research

- [AI engineering and agent orchestration](ai_lab/README.md)
- [Specification-driven development and AI architecture patterns](https://github.com/shai-ar/ai-engineering-research-lab)
- [Cloud-native product engineering and revenue management](docs/product-engineering.md)
- [Usage rating](lab/rating.py) and [resilience patterns](lab/resilience.py)
- [Application security threat model](docs/appsec-threat-model.md)
- [Security verification matrix](docs/security-verification.md)
- [Finding normalization](lab/findings.py) and [approval controls](lab/approvals.py)

## Data engineering research direction

Planned: ingestion contracts, schema evolution, CDC, streaming, batch processing, lakehouse storage, data quality, lineage, orchestration and feature pipelines. Current retrieval module is a lexical search baseline, not a complete data platform.

This repository is a technical knowledge base; personal credentials and career history are outside its scope.

## Engineering methodology and alternatives

See the [engineering approach and decision matrix](docs/engineering-approach.md) for design rationale, competing approaches, validation plans and security boundaries across algorithms, transactions, retrieval, integration, data, reliability, security, AI and cloud. Planned alternatives are not implemented capabilities.

## Rights and responsible contributions

[Rights notice](NOTICE.md) · [Security policy](SECURITY.md) · [Contribution policy](CONTRIBUTING.md). Public viewing and forking rights and existing third-party licenses remain unaffected. Secret audit checks the current checkout, not historical commits.

## Integrated enterprise reference

[Order-to-cash architecture and reproducible workflow](docs/enterprise-reference.md) — run `python -m lab.enterprise`. Synthetic local transaction, event recovery and read-only investigation.

## Independent engineering lessons

[Lesson library](lessons/README.md) · [Concurrent transactions and idempotency](lessons/001-concurrent-transactions/README.md)

### Cross-lab experiment: durable human approval (draft)

AI-assisted synthetic research, verified 2026-12-11: [AI lab PR #10](https://github.com/shai-ar/ai-engineering-research-lab/pull/10) extends the concurrent transaction lesson to context-bound, single-use human authorization. SQLite atomically consumes approval and inserts a queue record; a concurrent-consumption regression checks that only one competing consumer succeeds.

Evidence at [tested head 988ae57](https://github.com/shai-ar/ai-engineering-research-lab/commit/988ae575b8a36860dbde5a5d31ffeb29b669e80c): [specification regression](https://github.com/shai-ar/ai-engineering-research-lab/actions/runs/48671768023), [security verification](https://github.com/shai-ar/ai-engineering-research-lab/actions/runs/48671768013), and [secret audit](https://github.com/shai-ar/ai-engineering-research-lab/actions/runs/48671768020) succeeded. The experiment is unmerged and not deployed; no live model execution is claimed.

Reproduce from the AI lab at the tested commit: `python -m pip install -r requirements-ai.txt`, then `python -m unittest discover -s tests -v`. Central curriculum reconciliation is published for review in [Engineering Intelligence Lab PR #3](https://github.com/shai-ar/engineering-intelligence-lab/pull/3); its [secret audit](https://github.com/shai-ar/engineering-intelligence-lab/actions/runs/48929866862) succeeded at commit `ea785b5dfba0c780b4acf0b458dc810fb5620cac` (AI-assisted evidence reconciliation, 2026-12-12). Both documentation PRs remain draft and unmerged. Next: maintainer review, required-check coverage and project-board reconciliation. SQLite transaction correctness does not establish distributed exactly-once delivery.

[Central engineering curriculum](https://github.com/shai-ar/engineering-intelligence-lab/blob/main/ENGINEERING-CURRICULUM.md)

### Lesson 002 — Versioned event contracts and durable replay

[Lesson and reproducibility instructions](lessons/002-event-contract/README.md) · [Issue #2](https://github.com/shai-ar/engineering-portfolio/issues/2) · [PR #6](https://github.com/shai-ar/engineering-portfolio/pull/6). SQLite tenant-scoped acceptance and conflicting duplicate detection; not exactly-once external processing. Under review, not merged or deployed. Five PR workflows passed at `b46dc85c10103c1a19e479c5facf200e96e85449` ([regression run](https://github.com/shai-ar/engineering-portfolio/actions/runs/48750762869)); subsequent revisions require CI. Run `python -m unittest discover -s tests -v`.
