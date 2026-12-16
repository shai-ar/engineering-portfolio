# Review log

## Initial static analysis
- Ledger: parameterized queries and transaction rollback present; missing authentication, balance constraints, reconciliation and concurrent recovery tests.
- Retrieval: tenant filter present; caller identity is not verified by the library; corpus scan is unbounded.
- Algorithms: bounds checks and negative-weight rejection present; randomized differential testing remains pending.
- Integration: canonical mapping uses integer minor units and rejects malformed decimal strings; durable delivery and vendor runtime tests remain pending.

No independent human review or successful CI run is claimed here. Owner review and execution should be recorded with actual dates, commit identifiers and findings.


## Delivery review

| Boundary | Finding | Correction and remaining limit |
|---|---|---|
| Recovery policy | A non-finite threshold could prevent opening. An infinite cooldown could block recovery indefinitely. | Require a positive integer threshold, a finite positive cooldown and a callable clock. The caller still supplies a monotonic time source. |
| Retrieval | Duplicate IDs could occupy two ranks or pass unnoticed below the cutoff. | Reject duplicates within the requested tenant before scoring. The identity set adds linear storage. Other tenants remain outside the check. |

Run from the root with Python 3.11 or later.

```sh
python -m unittest discover -s tests -p test_recovery_acceptance.py -v
python -m unittest discover -s tests -p test_retrieval_determinism.py -v
bash scripts/acceptance.sh
```

These are implementation checks. Independent approval and integration evidence
remain separate gates in the [acceptance ledger](https://github.com/shai-ar/engineering-portfolio/issues/2#issuecomment-7770387692).
See the [rights and attribution notice](../NOTICE.md) for provenance.
