# Industry pattern experiments

Five executable local primitives: capped retry delay planning, semaphore bulkhead, SLO error-budget arithmetic, strict version-one event validation and bounded FIFO admission. Run python -m unittest discover -s tests -p test_industry_patterns.py -v.

These are deliberately small reference components, not distributed infrastructure. Retry planning does not execute calls or add jitter; callers must enforce deadlines and idempotency. Bulkheads are process-local. Queue is single-threaded and non-durable. Event validation assumes trusted upstream tenant identity. Error budget is arithmetic, not telemetry.

Reference: https://learn.microsoft.com/en-us/azure/architecture/patterns
