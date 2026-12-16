# Distributed enterprise reference

PostgreSQL atomic order/outbox, RabbitMQ durable queue with publisher confirms and manual acknowledgements, FastAPI bearer-authenticated tenant endpoints, optional Ollama advisory inference. The worker uses authoritative database amounts rather than trusting message amounts. At-least-once delivery with idempotent projection, not exactly-once messaging.

Generate four distinct random hexadecimal values locally (openssl rand -hex 32) and export DB_PASSWORD, BROKER_PASSWORD, TOKEN_A, TOKEN_B. Never commit them. Run docker compose up -d --build; install httpx from the manifest and run python distributed/smoke.py. For live inference run docker compose --profile ai up -d, docker compose exec ollama ollama pull qwen2.5:0.5b, then LIVE_MODEL=1 python distributed/smoke.py. Model download requires network and local compute. Review model license. Tear down with docker compose down (add -v only to delete disposable data).

CI runs real containers and a bounded 40-request concurrent smoke benchmark. Not enterprise-scale load evidence. API binds loopback only; static tenant bearer tokens are lab credentials, not OIDC. No TLS, separate database roles, broker ACL separation, HA, dead-letter recovery, production deployment, or pinned image digests. Worker combines relay and consumer; restart handles transient exceptions, but poison-message handling and monitoring need further work. Model receives only aggregate synthetic evidence and cannot execute tools. Live inference is opt-in locally; the [distributed integration workflow](https://github.com/shai-ar/engineering-portfolio/actions/workflows/distributed.yml) checks model download and advisory inference. Dependencies and images need vulnerability review before any real deployment.

Reference: https://www.rabbitmq.com/docs/confirms

For operator metrics, set a separate `METRICS_TOKEN` of at least 32 characters. See [operator isolation](../lessons/003-distributed-resilience/observability.md), the [architecture register](../lessons/003-distributed-resilience/architecture.md) and the [credential policy](credential-management.md).

[Release gates and operational runbook](release-runbook.md).
