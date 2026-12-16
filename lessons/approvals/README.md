# Four SQLite approval experiments

From the repository root run `PYTHONPATH=tests python -m unittest -v test_approval_lessons.ApprovalLessons.test_scope`.
Replace the final method with any entry below. Each lesson creates and closes a fresh database.
Run all four with `python -m unittest discover -s tests -p test_approval_lessons.py -v`.

| Method | Question | Expected outcome |
|---|---|---|
| test_identity_types | Can a numeric identity match a text identifier through SQLite affinity? | Type validation refuses it before SQL. The original actor retains access. |
| test_scope | What if one binding changes? | Actor, tenant, tool and target must all match. A failed request leaves the grant intact. |
| test_expiry | Is a grant valid at the exact deadline? | Strict expiry denies consumption. Change the fake clock to one tick earlier to compare. |
| test_single_winner | Can competing connections reuse a grant? | One delete succeeds. Vary the barrier and pool sizes together to repeat the race. |

The trusted issuer authenticates identities and controls the clock. SQLite serializes writers before
the expiry check. This trades writer concurrency for a simple decision boundary. A downstream
operation needs separate idempotency and recovery if a process exits after consumption.
Protect the database as sensitive state. Only use generated fixtures in these examples.
