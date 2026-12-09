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
