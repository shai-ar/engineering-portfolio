"""Compare retry-only and breaker policies using a synthetic clock."""
import json
from .resilience import Breaker

def run():
    results = {}
    for strategy in ("retry", "breaker"):
        now = 0
        attempts = 0
        rejected = 0
        successes = []
        breaker = Breaker(2, 3, lambda: now)
        def operation():
            nonlocal attempts
            attempts += 1
            if now < 6:
                raise OSError("synthetic outage")
            return True
        for now in range(12):
            for _ in range(2):
                try:
                    if strategy == "breaker":
                        breaker.call(operation)
                    else:
                        operation()
                    successes.append(now)
                    break
                except OSError:
                    continue
                except RuntimeError as exc:
                    if str(exc) != "circuit open":
                        raise
                    rejected += 1
                    break
        results[strategy] = dict(attempts=attempts, rejected=rejected,
                                 successes=len(successes), first_recovery=successes[0])
    return results

if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
