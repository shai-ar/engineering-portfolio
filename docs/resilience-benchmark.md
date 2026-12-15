# Resilience benchmark

Run `python -m lab.resilience_benchmark` from the repository root. Run `python -m unittest discover -s tests -v` for regression coverage.

The report records Python, SQLite and OS, 100 unique transfers with duplicate delivery, four workers, throughput and nearest-rank p50/p95/p99 latency. The deterministic outage lasts six ticks; retry permits three immediate attempts per tick, while the single-threaded breaker opens after two failures with a three-tick cooldown. Expected retry attempts: 22; breaker attempts: 6. Expected first recovery ticks: 6 and 7 respectively. These are assertions, not measured production results. The comparison illustrates reduced downstream calls at the cost of delayed recovery. No backoff, jitter or concurrent breaker admission is modeled.

Local checkout attempt failed: `fatal: unable to access 'https://github.com/shai-ar/engineering-portfolio.git/': Could not resolve host: github.com`. Subsequent [integrated regression and compilation](https://github.com/shai-ar/engineering-portfolio/actions/runs/49354696166/job/151885234016) passed at PR #38 revision `07040a248071758ba6e57f670777e0719714e1b8`. This does not establish a successful local checkout or production benchmark. Independent review and validation of subsequent revisions remain required. Related: #3 and #38.
