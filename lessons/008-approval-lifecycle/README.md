# P008 · Approval lifecycle

[Engineering lessons](../README.md) · [Workshop catalog](../013-engineering-workshop/README.md)

## Does a failed attempt consume the grant?

Issue one approval, switch tenants for the first attempt, then repeat the correct request twice. Run `python -m lessons P008` from the portfolio root.

```pycon
>>> from lab.approvals import Approvals
>>> store = Approvals(":memory:", clock=lambda: 10)
>>> scope = ("operator", "east", "export", "report")
>>> grant = store.issue(*scope)
>>> store.consume(grant, "operator", "west", "export", "report")
False
>>> store.consume(grant, *scope), store.consume(grant, *scope)
(True, False)
>>> store.close()
```

The [store](../../lab/approvals.py) checks every binding during deletion. An unrelated caller cannot invalidate the approval. Moving the delete before the checks would allow denial of service. Explore exercise 020 for the concurrent case.

## Experiments and verification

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

## Extending consumption to a durable queue

The [companion AI lab experiment](https://github.com/shai-ar/ai-engineering-research-lab/pull/10) consumes a context-bound grant and inserts a queue record in one SQLite transaction. That closes the gap between consumption and enqueueing. A worker still needs an idempotent downstream operation if it exits after delivery.

The [specification checks](https://github.com/shai-ar/ai-engineering-research-lab/actions/runs/48671768023), [security verification](https://github.com/shai-ar/ai-engineering-research-lab/actions/runs/48671768013) and [secret audit](https://github.com/shai-ar/ai-engineering-research-lab/actions/runs/48671768020) cover [the tested revision](https://github.com/shai-ar/ai-engineering-research-lab/commit/988ae575b8a36860dbde5a5d31ffeb29b669e80c). To reproduce in that repository at that revision, install its dependencies with `python -m pip install -r requirements-ai.txt` and run `python -m unittest discover -s tests -v`. The [merge commit](https://github.com/shai-ar/ai-engineering-research-lab/commit/035145fd4cb007480d97285263ce07fc31b45512) is recorded separately.
