# Distributed resilience — issue #3

[Architecture and acceptance register](architecture.md)

## Reproduce merged experiments

```sh
python -m lab.load_harness
python -m unittest discover -s tests -v
```

- Concurrent ledger: bounded workload, duplicate keys, balance conservation, throughput and latency percentiles.
- Durable outbox: atomic order/event creation, crash before acknowledgement, idempotent replay.
- [Network replication](network-replication.md): loopback HTTP failure and repair.
- [Persistent replicas](persistent-replicas.md): independent processes, durable state and restart.
- [Durable saga](durable-saga.md): persistent cursor, replay and compensation.
- CAP/PACELC, quorum, convergence, retry, dead-letter, bulkhead and order-flow teaching models: `lab/distributed_examples.py`.

PRs #9, #12, #13, #14 and #15 are merged. Broker recovery, HTTP observability and consensus extensions are tracked in PRs #16–18. Combined validation remains pending. These experiments do not establish production capacity, custom consensus or production deployment.

### Reproduce a bounded workload

`python -m lab.load_harness --count 200 --workers 4` reports throughput, nearest-rank p50/p95/p99 latency, ledger invariants, workload parameters and Python/SQLite/platform versions. Count is bounded to 1–10,000 and workers to 1–16. Compare repeated runs on the same host; this is a local SQLite workload, not a production capacity estimate.
