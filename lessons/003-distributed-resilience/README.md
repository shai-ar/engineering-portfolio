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

PRs #9, #12, #13, #14 and #15 are merged. Broker recovery, HTTP observability and consensus extensions are tracked in PRs #16–18. Combined validation passed on the main baseline `9cb423fa` (see operational validation below); subsequent revisions require their own checks. These experiments do not establish production capacity, custom consensus or production deployment.

## Operational validation

- [Architecture and acceptance register](architecture.md)
- [Structured span tracing](span-tracing.md)
- [Live trace collection and outage recovery](live-collection.md)
- [Broker recovery](broker-recovery.md)
- [Consensus recovery](consensus.md)

The eleven main workflows passed on [9cb423fa](https://github.com/shai-ar/engineering-portfolio/commit/9cb423fa6274b80c90de9309cdd6959bafe94602). These are local synthetic experiments, not production deployment evidence.
