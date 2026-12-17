# P001 · Concurrent transactions

[Lessons](../README.md) · [Ledger source](../../lab/ledger.py) · [Concurrent tests](../../tests/test_concurrent_ledger.py) · [Issue #1](https://github.com/shai-ar/engineering-portfolio/issues/1)

## When does a retry move money twice?

A client repeats a transfer after losing the response. Predict the two return values and balances before running the example. Run `python -m lessons P001` from the portfolio root.

```pycon
>>> from lab.ledger import Ledger
>>> ledger = Ledger(":memory:")
>>> ledger.transfer("t1", "source", "sink", 7)
True
>>> ledger.transfer("t1", "source", "sink", 7)
False
>>> ledger.transfer("t1", "source", "sink", 8)
Traceback (most recent call last):
...
ValueError: idempotency conflict
>>> ledger.balance("source"), ledger.balance("sink")
(-7, 7)
>>> ledger.close()
```

A stable key identifies one intent. A changed amount must fail even though a second balanced posting would still sum to zero. The in-memory example isolates identity. The file-backed tests below exercise contention and rollback.

## Problem and contract

Multiple clients submit transfers concurrently. A successful transfer must append exactly two opposite signed integer postings, once per idempotency key. Identical replay returns false; changed payload under the same key raises a conflict. The winning request in a race is nondeterministic; the conflict rule is deterministic. This is a synthetic single-currency accounting primitive, not a banking service.

## First principles and implementation

[Ledger source](../../lab/ledger.py) uses a unique transfer key, parameterized SQL, WAL and BEGIN IMMEDIATE. Each thread owns a connection; the database serializes writers. The transaction contains both postings and the transfer record. A failed second posting rolls back the first posting and transfer record. No shared Python mutex is needed across processes.

[Executable tests](../../tests/test_concurrent_ledger.py) synchronize contenders using a barrier and verify persisted state after connections close.

| Shared test vector | Requests | Expected durable result |
|---|---|---|
| Distinct keys | 8 × 7 units | 8 transfers, 16 entries, balances -56/+56 |
| Identical key and payload | 8 × 11 units | 1 created, 7 replays, balances -11/+11 |
| Same key, distinct amounts | 3, 5, 7, 9 | 1 created, 3 conflicts; balances equal winning amount |
| Injected credit failure | 13 units | zero entries; retry after removing fault succeeds |

Run from repository root with Python 3.11+:

```sh
python -m unittest discover -s tests -p test_concurrent_ledger.py -v
python -m unittest discover -s tests -v
```

## Complexity and alternatives

Unique-key lookup is typically logarithmic in transfer count with a B-tree; each transfer adds a constant number of rows and index updates. Actual latency includes lock wait, journal writes and storage synchronization. The current balance query scans entries because account has no dedicated index. Storage grows linearly with transfers. These are analytical estimates, not measured throughput.

SQLite serialized writers simplify invariants but bound write concurrency. PostgreSQL can use unique constraints, row-level locks and transactions; if balances become mutable, acquire locks in stable account order. Optimistic concurrency uses version-checked updates and bounded whole-transaction retries; it trades lock waiting for conflict/retry overhead. Java/JDBC, Go/database/sql and C#/ADO.NET can implement the same contract with independent connections and the vectors above; no alternative runtime is implemented in this lesson.

## API and security implications

Proposed HTTP contract: POST /transfers with authenticated tenant context, Idempotency-Key header, debit/credit identifiers and integer minor units. Return 201 on creation, 200 on identical replay, 409 on changed payload; map transient database contention to a retryable response with bounded backoff. Do not retry validation errors. The current ledger has no tenant isolation, authorization, overdraft rule, currency conversion, audit retention or HTTP adapter. A production design must scope keys and accounts by authenticated tenant and define durable replay response semantics. No performance or production claims.

## References

- [SQLite transaction semantics](https://www.sqlite.org/lang_transaction.html)
- [SQLite WAL](https://www.sqlite.org/wal.html)
- [PostgreSQL transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html)
- [Python sqlite3](https://docs.python.org/3/library/sqlite3.html)

[Regression history](https://github.com/shai-ar/engineering-portfolio/actions/workflows/ci.yml) · [Next lesson — Versioned events](../002-event-contract/README.md)
