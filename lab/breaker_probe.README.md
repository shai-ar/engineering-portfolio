# Circuit breaker recovery boundaries

Run `python -m lab.breaker_probe` and `python -m unittest discover -s tests -p test_breaker_boundaries.py -v` from the repository root. A synthetic outage lasts five ticks; the breaker allows a probe every three ticks after failure. The failed probe at tick 3 restarts cooldown, so the first successful probe is at tick 6. This demonstrates delayed recovery and suppressed backend calls, not concurrent half-open admission or production latency.
