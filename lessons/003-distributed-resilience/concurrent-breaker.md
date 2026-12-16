# Concurrent circuit breaker

Run `python -m unittest discover -s tests -p test_concurrent_breaker.py -v` from the repository root. Event-controlled synthetic operations exercise exclusive half-open admission and stale completion fencing. A lock protects state transitions, not backend execution. Already admitted operations are not cancelled; this is process-local admission control, not a distributed concurrency limit. CI evidence is tracked in the review PR.
