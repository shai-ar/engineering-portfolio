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

[Central engineering curriculum](https://github.com/shai-ar/engineering-intelligence-lab/blob/main/ENGINEERING-CURRICULUM.md)

### Lesson 002 — Versioned event contracts and durable replay

[Lesson and reproducibility instructions](lessons/002-event-contract/README.md) · [Issue #2](https://github.com/shai-ar/engineering-portfolio/issues/2) · [PR #6](https://github.com/shai-ar/engineering-portfolio/pull/6). SQLite tenant-scoped acceptance and conflicting duplicate detection; not exactly-once external processing. Merged via PR #6 at `3b33c634e4f3e74f246ef49083397cae26f6bab2`; five post-merge workflows passed ([regression](https://github.com/shai-ar/engineering-portfolio/actions/runs/48846566119)). Follow-up [PR #8](https://github.com/shai-ar/engineering-portfolio/pull/8) is draft; historical [regression job](https://github.com/shai-ar/engineering-portfolio/actions/runs/48875342418/job/150302428960) recorded 48 passing tests including crash recovery at head `97759261d3f713ef0eea68c151a40ddeebd2c0e8` (synthetic merge `7bbcea5b4b80fa85750d9a26768d00ea8fec0dac`). For revision-specific CI and regression results, see the [maintained PR evidence checkpoint](https://github.com/shai-ar/engineering-portfolio/pull/8#issuecomment-7646780855). Subsequent revisions require fresh CI. Production deployment unverified. Run `python -m unittest discover -s tests -v`.

## Engineering capability milestones

See [MILESTONES.md](MILESTONES.md) for outcome-oriented milestones, acceptance gates, reproducible evidence, project-board mapping and limitations.
