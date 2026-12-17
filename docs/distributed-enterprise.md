# Distributed enterprise reference

PostgreSQL atomic order/outbox, RabbitMQ durable queue with publisher confirms and manual acknowledgements, FastAPI bearer-authenticated tenant endpoints, optional Ollama advisory inference. The worker uses authoritative database amounts rather than trusting message amounts. At-least-once delivery with idempotent projection, not exactly-once messaging.

## Reproduce the integration check

From the repository root, export four distinct random hexadecimal values for `DB_PASSWORD`, `BROKER_PASSWORD`, `TOKEN_A` and `TOKEN_B`. Generate each with `openssl rand -hex 32`. Keep them out of source control. Use Docker Compose v2 with support for `--wait` and install the HTTP client in an isolated Python environment.

```sh
python -m pip install httpx==0.28.1
docker compose up -d --build
python distributed/smoke.py
```

The smoke check verifies tenant isolation, duplicate delivery and conflicting input. It measures 40 concurrent submissions after a single initial order. Expect 41 new reconciled orders and a revenue increase of 1,025 minor units. This is a bounded integration test.

## Live advisory

The [distributed integration workflow](https://github.com/shai-ar/engineering-portfolio/actions/workflows/distributed.yml) requires this phase. To run it locally, review the model license and allow network access for the download. Keep the synthetic stack idle after the first smoke check.

```sh
docker compose --profile ai up -d --wait --wait-timeout 90 ollama
sh distributed/pull-model.sh
python distributed/verify_advisory.py
```

| Phase | Evidence and failure behavior |
|---|---|
| Startup | Compose waits for a successful Ollama API probe. An unhealthy service fails the step. |
| Download | The default model is `qwen2.5:0.5b`. Up to three attempts are separated by waits of five and ten seconds. CI bounds this step to five minutes. |
| Inference | One request to `/investigate` must return nonempty text, the same aggregate evidence as `/report` and a Boolean false for action authority. A failure stops the check. |

The standalone advisory check does not create orders. If another client updates the tenant between the report and the investigation, the evidence comparison can fail. The earlier `LIVE_MODEL=1 python distributed/smoke.py` command still runs a full order workload followed by inference. The test verifies the response contract, not the factual quality of generated prose. The model receives only aggregate synthetic evidence and cannot execute tools.

Tear down the stack with `docker compose --profile ai down`. Add `-v` only when intentionally discarding disposable data, including the model cache.

## Limitations

The API binds to loopback. Static tenant tokens are lab credentials. This reference omits OIDC, TLS, separate database roles, broker ACL separation, high availability, dead-letter recovery and pinned image digests. The worker combines the relay and consumer. Restart handles transient failures, while poison-message recovery and monitoring require additional work. Review dependencies and images before any deployment.

Reference: https://www.rabbitmq.com/docs/confirms

For operator metrics, set a separate `METRICS_TOKEN` of at least 32 characters. See [operator isolation](../lessons/003-distributed-resilience/observability.md), the [architecture register](../lessons/003-distributed-resilience/architecture.md) and the [credential policy](credential-management.md).

[Release gates and operational runbook](release-runbook.md).
