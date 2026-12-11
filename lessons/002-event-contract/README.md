# Lesson 002 — Versioned event contracts and durable replay

Status: Merged via PR #6 at `3b33c634e4f3e74f246ef49083397cae26f6bab2`; five post-merge workflows passed ([regression](https://github.com/shai-ar/engineering-portfolio/actions/runs/48846566119)). Follow-up crash test passed locally against blob-matched replay and normalization source; follow-up CI pending. Production deployment unverified.

[Issue #2](https://github.com/shai-ar/engineering-portfolio/issues/2) · [PR #6](https://github.com/shai-ar/engineering-portfolio/pull/6)

Python 3.11+ and SQLite, synthetic data only. From repository root run `python -m unittest discover -s tests -v`. For replay alone run `python -m unittest discover -s tests -p test_replay.py -v`.

The [contract](../../lab/event_contract.py) maps v1 decimal strings and v2 integer minor units to one canonical event. The [ledger](../../lab/replay.py) uses a tenant/event composite primary key and BEGIN IMMEDIATE to serialize acceptance; identical replays return false and conflicting content raises ReplayConflict. Tests cover reopening the database, cross-version equivalence, tenant isolation and 32 concurrent attempts.

API-led integration can validate synchronously; asynchronous messaging needs durable deduplication and acknowledgement after commit. MuleSoft/Boomi adapters could map partner payloads to this contract; vendor runtimes are not deployed. Alternatives include PostgreSQL unique constraints and transactional outbox for external effects. Upstream authentication is assumed; tenant context must not come from untrusted payloads. Acceptance is atomic, not exactly-once external processing. The follow-up `python -m unittest discover -s tests -p test_replay_crash.py -v` exercises real SQLite commit boundaries with subprocess `os._exit` before and after commit, checks reopening, redelivery and conflict preservation. One test with two subcases passed locally against the exact merged source blobs. This is process-exit testing, not power-loss or broker recovery; load and broker recovery remain unverified.
