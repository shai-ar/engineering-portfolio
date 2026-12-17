# P010 · SQLite isolation

[Engineering lessons](../README.md) · [Workshop catalog](../013-engineering-workshop/README.md)

## What if two clients both saw the last unit?

Both callers read version zero. Replay their conditional updates in sequence to isolate the stale-write decision from lock scheduling. Run `python -m lessons P010` from the portfolio root.

```pycon
>>> import sqlite3
>>> db = sqlite3.connect(":memory:")
>>> _ = db.execute("CREATE TABLE stock(qty INTEGER, version INTEGER)")
>>> _ = db.execute("INSERT INTO stock VALUES (1, 0)")
>>> def reserve(version):
...     sql = "UPDATE stock SET qty=qty-1, version=version+1 WHERE version=? AND qty>0"
...     return db.execute(sql, (version,)).rowcount
>>> reserve(0), reserve(0), reserve(1)
(1, 0, 0)
>>> db.execute("SELECT qty, version FROM stock").fetchone()
(0, 1)
>>> db.close()
```

A fresh version alone cannot authorize an empty reservation. Try starting with two units to separate a stale version from depleted stock. The [two-connection tests](../../tests/test_persistence_lessons.py) also exercise writer contention and snapshots.

## Experiments and verification

Run `PYTHONPATH=tests python -m unittest -v test_persistence_lessons.Persistence.test_snapshot`
from the root with Python 3.11+ and SQLite WAL support. Substitute any final method below.
Use `python -m unittest discover -s tests -p test_persistence_lessons.py -v` for the batch.
Each run creates a temporary inventory of five red and two blue items and two connections.
The sequential interleaving makes the observation repeatable without timing assumptions.

| Method | Question | Observe and extend |
|---|---|---|
| test_snapshot | When does a reader see a concurrent commit? | A read transaction keeps the original five until commit. Move its first read after the write to see when the snapshot starts. |
| test_writer_admission | Does WAL allow two simultaneous writers? | A second immediate transaction receives SQLITE_BUSY with zero timeout. Rollback releases the reservation. Compare a deferred transaction. |
| test_compare_and_swap | How can a stale client detect a conflict? | A version predicate leaves zero updated rows on the second attempt. Refresh the version and retry only if the business request is still valid. |
| test_savepoint | Can a required reservation survive a failed optional bundle? | Rollback to the savepoint restores both optional quantities. The outer commit publishes only the required change. Try rolling back the whole transaction. |

The version predicate protects a single stock row. Cross-row invariants need a transaction.
These file-backed examples assume local storage and do not simulate replication.
