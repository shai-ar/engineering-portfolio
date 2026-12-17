# P003 · Distributed resilience

[Lessons](../README.md) · [Architecture](architecture.md) · [Benchmark design](../../docs/resilience-benchmark.md) · [Workflow history](https://github.com/shai-ar/engineering-portfolio/actions)

## What does the cooldown cost?

The service recovers at tick six. Estimate the number of backend calls saved and the delay before the first successful response. Run `python -m lessons P003` from the portfolio root.

```pycon
>>> from lab.resilience_benchmark import compare
>>> timeline = compare()
>>> retry, breaker = timeline["retry"], timeline["breaker"]
>>> retry["attempts"] - breaker["attempts"]
16
>>> breaker["success_ticks"][0] - retry["success_ticks"][0]
1
```

The breaker saves sixteen attempts but leaves one healthy tick unused. Try the second timeline below before selecting a policy. A logical tick measures ordering here. Wall-clock tail latency needs a separate load test.

How many requests should a client send during an outage? Compare immediate retries with a circuit breaker, then inspect the cost of duplicate delivery in a local ledger.

## Run locally

From the repository root, use Python 3.11+ with SQLite.

```sh
python -m lab.resilience_benchmark
python -m lab.load_harness --count 200 --workers 4
python -m unittest discover -s tests -p 'test_*breaker*.py' -v
```

The benchmark uses a simulated clock. The backend recovers at tick 6.

| Policy | Downstream attempts | First successful tick |
|---|---:|---:|
| Up to three attempts per tick | 22 | 6 |
| Breaker with a three-tick cooldown | 6 | 7 |

The breaker makes fewer calls but discovers recovery one tick later. [Concurrent probe tests](concurrent-breaker.md) check that only one caller probes at a time.

The second command submits 200 unique transfers twice. Look for 200 accepted transfers, 200 duplicates and 400 entries. It reports throughput and nearest-rank p50, p95 and p99 latency. Compare repeated runs on the same host. The harness supports 1–10,000 transfers and 1–16 workers.

## Compare retry budgets

Run `python -m lab.breaker_experiment` for a second scenario. Both policies now permit up to two attempts per tick for 12 ticks. Two failures at tick 0 open the breaker immediately. The failed probe at tick 3 renews cooldown until tick 6. Both policies recover at tick 6, with 18 backend calls for retries and 9 for the breaker. The breaker rejects five calls before they reach the backend.

Run `python -m lab.breaker_probe` to isolate the [cooldown boundary](../../lab/breaker_probe.README.md). The backend becomes healthy at tick 5 but must wait until tick 6 for the next probe.

## Choose a failure scenario

| Experiment | Observation |
|---|---|
| [Network interruption](network-replication.md) | Disconnect and repair an HTTP replica on loopback. |
| [Persistent replica restart](persistent-replicas.md) | Compare persisted state before and after a process exit. |
| [Durable saga](durable-saga.md) | Resume a workflow and compensate completed steps. |
| [Broker recovery](broker-recovery.md) | Inspect delivery and projection after a RabbitMQ restart. |
| [Consensus](consensus.md) | Observe quorum loss and recovery in a separate etcd cluster. |
| [Request correlation](trace-propagation.md) · [Structured spans](span-tracing.md) | Trace a request across the API, database and worker. |
| [Live collection](live-collection.md) · [Operator metrics](observability.md) | Inspect collector outages and access to aggregate metrics. |

The [distributed setup](../../docs/distributed-enterprise.md) uses containers. The standalone replica and saga experiments run separately from the order API. These exercises do not measure production capacity.
