# Enterprise integration and resilience architecture

The Compose reference uses an authenticated FastAPI service, PostgreSQL transactional order/outbox tables, RabbitMQ durable messages and a worker with publisher confirmations and idempotent projections. The optional local model consumes reconciliation counts only and cannot authorize actions.

```mermaid
flowchart LR
  Client --> API
  API --> DB[(PostgreSQL orders and outbox)]
  DB --> Worker
  Worker --> MQ[(RabbitMQ)]
  MQ --> Worker
  Worker --> Projection[(PostgreSQL projection)]
  API --> Projection
```

## Acceptance register

| Capability | Evidence |
|---|---|
| Concurrent ledger | PR #9; load harness and invariant tests |
| Network replication | PR #12; loopback failure and repair |
| CAP/PACELC and mechanisms | PR #13; 62 regression tests, five successful CI workflows |
| Persistent replicas | PR #14; process termination and restart test |
| Durable saga | PR #15; 64 regression tests, five successful CI workflows |
| Broker restart | PR #16; dedicated broker recovery workflow passed at 4f864dc6 |
| HTTP metrics | PR #17 and #22; operator isolation passed |
| Consensus | PR #18; quorum recovery passed
| Structured tracing | PR #20 and #28; trace hierarchy passed |
| Live collection | PR #29; collector outage recovery passed | |

Run `python -m unittest discover -s tests -v` from the root. For the broker and consensus experiments use the commands documented in their respective PRs . Each experiment has its own acceptance boundary; the saga and replica harnesses are not wired into the order API. The etcd cluster is a separate consensus experiment, not the database's replication mechanism.

## Verified baseline

All eleven workflows passed on main `9cb423fa6274b80c90de9309cdd6959bafe94602`, including [combined regression](https://github.com/shai-ar/engineering-portfolio/actions/runs/49055396140) and [live trace collection](https://github.com/shai-ar/engineering-portfolio/actions/runs/49055395872). See [live collection](live-collection.md) for reproduction and limitations.

## Limitations

Local single-host environment, synthetic data, no production deployment. Multi-host failover and production-grade telemetry remain outside this local reference. No exactly-once transport guarantee. The application uses idempotent projection writes to tolerate repeated delivery.
