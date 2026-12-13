# Live trace collection

Optional synthetic telemetry receiver on the internal Compose network. Start with `docker compose -f compose.yaml -f compose.tracing.yaml up -d --build`. Existing credentials and database migration prerequisites apply. Inspect `docker compose -f compose.yaml -f compose.tracing.yaml logs collector`. No host collector port is published.

The API and worker preserve local span logs and send best-effort UDP records. The receiver validates bounded payloads and emits allowlisted fields. No authentication, encryption, delivery guarantee, persistent trace storage or OTLP compatibility is claimed. DNS resolution may exceed the socket timeout; this is not a hard latency guarantee.

Run `sh distributed/live-trace-test.sh` only in a disposable environment with generated credentials and free local port 8000. The test uses a unique Compose project and removes its volumes. It verifies live hierarchy and successful order projection after collector shutdown.
