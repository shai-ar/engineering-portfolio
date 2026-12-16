# Resilience acceptance

Run from the repository root:

```sh
python -m unittest discover -s tests -p test_recovery_acceptance.py -v
```

Synthetic clock tests verify cooldown rejection, failed probe renewal, successful reset and invalid policy rejection. Two tests passed locally against the retrieved main-branch breaker source (blob e4e7c3e95d19814ec9c25913ff7781a8214ecc70). Subsequent [integrated regression and compilation](https://github.com/shai-ar/engineering-portfolio/actions/runs/49354696166/job/151885234016) passed at PR #38 revision `07040a248071758ba6e57f670777e0719714e1b8`. Independent review and validation of subsequent revisions remain required. For exclusive admission and interrupted probes run `python -m unittest discover -s tests -p test_concurrent_breaker.py -v`. Related: #3.
