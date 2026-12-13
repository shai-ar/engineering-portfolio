# Cross-service correlation

Fresh disposable Compose databases initialize the trace_id column automatically. For an existing local database, stop API and worker, back up the database, and apply `docker compose exec -T db psql -v ON_ERROR_STOP=1 -U lab -d lab < distributed/migrations/001_trace_id.sql` before rebuilding the application. The migration is additive and idempotent; old outbox rows retain null correlation IDs. Do not remove persistent volumes to upgrade.

Run `sh distributed/trace-recovery.sh` in a fresh disposable project with the required credentials. The workflow compares the generated HTTP response request ID with the worker's projection-commit log. No business payload or credential is used as the correlation identifier. CI pending. This is cross-service correlation, not OpenTelemetry spans or a production monitoring deployment.
