# Engineering Intelligence Lab

Personal engineering portfolio maintained by [Shailesh Arora](https://github.com/shai-ar).
Rights in original contributions are reserved as described in the
[rights and attribution notice](NOTICE.md). The reference implementations
use synthetic data for education and review.

## Engineering workshop

The [curriculum](lessons/workshop/README.md) contains 150 required exercises
across twelve subjects and 31 electives. Run from this directory with Python
3.11 or later and SQLite.

```sh
python -m lessons.workshop list
python -m lessons.workshop core
python -m lessons.workshop all
bash scripts/acceptance.sh
```

[Review findings](docs/review-log.md) · [Acceptance procedure](docs/integrated-acceptance.md) · [Revision evidence](https://github.com/shai-ar/engineering-portfolio/issues/2#issuecomment-7770387692)

## Selected implementations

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
- [Security policy](SECURITY.md) and [Technical review findings](docs/review-log.md)
- [Successful regression CI run](https://github.com/shai-ar/engineering-portfolio/actions/runs/48203120729)

## Further study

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

[Lesson and reproducibility instructions](lessons/002-event-contract/README.md) · [Issue #2](https://github.com/shai-ar/engineering-portfolio/issues/2) · [PR #6](https://github.com/shai-ar/engineering-portfolio/pull/6). SQLite tenant-scoped acceptance and conflicting duplicate detection; not exactly-once external processing. The baseline merged in [3b33c63](https://github.com/shai-ar/engineering-portfolio/commit/3b33c634e4f3e74f246ef49083397cae26f6bab2). The [crash recovery extension](https://github.com/shai-ar/engineering-portfolio/pull/48) has separate review evidence.


### Network resilience extension

[HTTP replica disconnection and state repair](lessons/003-distributed-resilience/network-replication.md) — loopback transport, bounded input validation, state transfer and circuit-breaker recovery tests. Merged in [PR #12](https://github.com/shai-ar/engineering-portfolio/pull/12). The experiment covers loopback transport. It does not establish consensus or production readiness.

## Enterprise resilience architecture

[Architecture, reproduction and acceptance register](lessons/003-distributed-resilience/architecture.md). Includes merged transactional, network, persistent replica and saga experiments; pending extensions are explicitly tracked.
