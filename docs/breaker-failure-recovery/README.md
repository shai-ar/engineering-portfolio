# Recovery probe failure boundaries

Run `python -m unittest discover -s tests -p test_concurrent_breaker.py -v` from the repository root. Synthetic clock tests verify that failed and interrupted recovery probes renew the cooldown and release exclusive admission for the next eligible call. No external service or real-time sleep is required. Process-local behavior only; backend cancellation and distributed coordination are outside scope.

Baseline: [PR #34 regression](https://github.com/shai-ar/engineering-portfolio/actions/runs/49085165715). Revision `cab0b232569779733ab970bac89c071f2f057193`: [combined regression and compilation passed](https://github.com/shai-ar/engineering-portfolio/actions/runs/49089851696/job/151003658659). Parent integration and maintainer approval remain pending; subsequent revisions require independent CI validation. Dec 14 resilience milestone, issue #3.
