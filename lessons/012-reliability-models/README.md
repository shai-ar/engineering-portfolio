# P012 · Reliability models

[Engineering lessons](../README.md) · [Workshop catalog](../013-engineering-workshop/README.md)

## When does a straggler affect the caller?

Compare a two-replica read with waiting for every response. Increase one slow response, then slow the second replica as well. Run `python -m lessons P012` from the portfolio root.

```pycon
>>> from lab.distributed_examples import latency_model
>>> samples = [[2, 4, 8], [2, 4, 800], [2, 400, 800]]
>>> [latency_model(row, 2) for row in samples]
[4, 4, 400]
>>> [latency_model(row, 3) for row in samples]
[8, 800, 800]
```

For two required replies the middle completion controls latency. Extra replicas only help while enough responses arrive promptly. Compare the [breaker timeline](../003-distributed-resilience/README.md) before adding retries that could amplify load.

## Experiments and verification

From the repository root run `PYTHONPATH=tests python -m unittest -v test_reliability_lessons.Reliability.test_partition`.
Substitute any method below. Run the batch with
`python -m unittest discover -s tests -p test_reliability_lessons.py -v`.
The [simulator](../../lab/distributed_examples.py) uses a shared logical clock and no network.

| Method | Question | Prediction and variation |
|---|---|---|
| test_partition | Can a minority update replace a majority value? | An available write wins during last-write-wins repair. Reverse write order to change the winner. |
| test_quorum_latency | How many slow replicas affect a majority? | One straggler leaves latency at four. A second raises it to 400. Compare with unanimity. |
| test_backoff | Will six attempts fit a twenty-second deadline? | Five simulated waits already exceed the deadline. The cap applies before jitter. Reduce attempts and recalculate. |
| test_error_budget | How should unequal windows combine? | Add absolute remaining failures. Ten failures use the whole budget across ten thousand requests. One more causes a deficit. |

These models omit clock skew, real request duration and production traffic distributions.
A quorum in the simulator alone cannot establish consensus or linearizability.
