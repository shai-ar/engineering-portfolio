# HTTP observability

The API emits generated request IDs in `X-Request-ID`, request duration and status logs, and bounded Prometheus-format counters at authenticated `/metrics`. Counters reset on process restart and aggregate across tenants; access is restricted to existing lab tokens, not a separate operator role. No request bodies, tokens or order identifiers are logged by this middleware. Run `python -m unittest discover -s tests -p 'test_telemetry.py' -v`. CI pending. This is HTTP instrumentation, not cross-service distributed tracing or a deployed monitoring stack.
