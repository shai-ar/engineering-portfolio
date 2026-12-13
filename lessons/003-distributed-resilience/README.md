# Distributed resilience — issue #3

Run from repository root:

```sh
python -m lab.load_harness
python -m unittest discover -s tests -p 'test_load_harness.py' -v
python -m unittest discover -s tests -p 'test_durable_events.py' -v
```

The bounded workload uses separate SQLite connections, duplicate keys, balance conservation, entry counts, measured throughput and nearest-rank p50/p95/p99 latency. It is not a production capacity estimate.

The durable outbox experiment atomically creates an order and event, commits an idempotent projection in a child process, exits before acknowledgement, then verifies redelivery and acknowledgement. Shared SQLite is not a remote broker or distributed transaction.

Local isolated suite: 12 tests passed (1.210s), including nine teaching-model tests not yet published on this branch. CI and maintainer review pending. Next: publish CAP/PACELC and saga teaching models, then separate networked processes and broker recovery. Worker 3 owns central curriculum/project reconciliation. No deployment claimed.


### Network resilience extension

[HTTP replica disconnection and state repair](network-replication.md) — loopback transport, bounded input validation, state transfer and circuit-breaker recovery tests. Review: [PR #12](https://github.com/shai-ar/engineering-portfolio/pull/12). CI and merge pending; not a consensus or production deployment claim.


## Distributed mechanism models

Run `python -m unittest discover -s tests -p 'test_distributed_examples.py' -v`. Nine local tests passed: CAP policy, PACELC latency model, quorum loss, convergence, bounded retry, duplicate/dead-letter handling, saga compensation, queue admission and order flow. These deterministic models use a shared logical clock and in-memory state; they do not implement consensus, durable messaging or distributed transactions. Network transport and durable outbox experiments are separately merged in PRs #12 and #9. CI for this extension is pending.
