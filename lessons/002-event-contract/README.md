# Lesson 002 — Versioned event contracts and durable replay

Status: review branch; isolated replay tests passed (4 tests); five workflows passed at `80b1f1d58d6e96f3fe4ad770138fb2366b36a32b` ([regression evidence](https://github.com/shai-ar/engineering-portfolio/actions/runs/48798280581)); subsequent revisions require CI. Not deployed.

[Issue #2](https://github.com/shai-ar/engineering-portfolio/issues/2) · [PR #6](https://github.com/shai-ar/engineering-portfolio/pull/6)

Python 3.11+ and SQLite, synthetic data only. From repository root run `python -m unittest discover -s tests -v`. For replay alone run `python -m unittest discover -s tests -p test_replay.py -v`.

The [contract](../../lab/event_contract.py) maps v1 decimal strings and v2 integer minor units to one canonical event. The [ledger](../../lab/replay.py) uses a tenant/event composite primary key and BEGIN IMMEDIATE to serialize acceptance; identical replays return false and conflicting content raises ReplayConflict. Tests cover reopening the database, cross-version equivalence, tenant isolation and 32 concurrent attempts.

API-led integration can validate synchronously; asynchronous messaging needs durable deduplication and acknowledgement after commit. MuleSoft/Boomi adapters could map partner payloads to this contract; vendor runtimes are not deployed. Alternatives include PostgreSQL unique constraints and transactional outbox for external effects. Upstream authentication is assumed; tenant context must not come from untrusted payloads. Acceptance is atomic, not exactly-once external processing. Abrupt process termination, load and broker recovery remain unverified.
