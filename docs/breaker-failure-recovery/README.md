# Recovery probe failure boundaries

Run `python -m unittest discover -s tests -p test_concurrent_breaker.py -v` from the repository root. Synthetic clock tests verify that failed and interrupted recovery probes renew the cooldown and release exclusive admission for the next eligible call. No external service or real-time sleep is required. Process-local behavior only; backend cancellation and distributed coordination are outside scope.

[Original concurrency regression](https://github.com/shai-ar/engineering-portfolio/actions/runs/49085165715) · [Integrated resilience guide](../../lessons/003-distributed-resilience/README.md) · [Recovery tests](../../tests/test_concurrent_breaker.py)

The [combined regression and compilation job](https://github.com/shai-ar/engineering-portfolio/actions/runs/49089851696/job/151003658659) passed for revision `cab0b232569779733ab970bac89c071f2f057193` of PR #35. Run the tests above for the current checkout.
