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

### Compare retry and breaker policies

Run `python -m lab.breaker_experiment` for a deterministic 12-tick experiment with a six-tick outage, at most two attempts per tick, and a breaker threshold of two failures with a three-tick cooldown. Compare backend attempts, rejected calls and first recovery tick. This is a single-threaded teaching model, not a latency or production capacity benchmark.
