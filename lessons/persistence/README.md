# Four inventory consistency experiments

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
