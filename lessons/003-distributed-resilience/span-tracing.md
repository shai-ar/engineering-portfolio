# Structured distributed tracing

The HTTP root span identity is persisted with the outbox event and transported in RabbitMQ headers. The projection worker emits a child span after its database transaction. JSON records contain trace and span identifiers, parent identity, start time, monotonic duration and status. No order payload or credential is included.

Apply `distributed/migrations/001_trace_id.sql` before upgrading an existing database; it adds nullable trace and parent columns. Stop writers and back up first. Existing messages without parent identity remain valid independent roots.

The disposable trace recovery workflow checks the migration and joins actual API and worker logs by trace and parent identity. This is local structured tracing, not an OpenTelemetry SDK or external collector. No production retention, sampling or clock synchronization guarantee.

## Collect traces

```sh
docker compose logs --no-color api worker | python -m distributed.collect_spans > traces.json
```

The offline collector groups by trace ID, deduplicates span IDs and reports missing parents. Use bounded disposable log sets; it retains records in memory. It is not a live OTLP receiver.
