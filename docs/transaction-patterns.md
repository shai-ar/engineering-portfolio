# Transaction and messaging patterns

Six local examples: atomic order/outbox insertion, replay conflict detection, optimistic version checks, reverse compensation, tenant-keyed TTL cache and retry/dead-letter routing. Run `python -m unittest discover -s tests -p test_transaction_patterns.py -v`.

SQLite is local; no broker, outbox relay, durable saga, actual dead-letter queue or replay authorization is implemented. Consumer records are not external side effects. Saga actions must be atomic or independently recoverable. Cache is process-local, single-threaded and assumes trusted tenant identity and immutable values. No distributed guarantees or production benchmarks.
