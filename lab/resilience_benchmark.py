"""Bounded synthetic resilience acceptance report."""
import json
import platform
import sqlite3
from .load_harness import run
from .resilience import Breaker

def compare():
    results = {}
    for policy in ("retry", "breaker"):
        now = [0]
        attempts = []
        successes = []
        breaker = Breaker(2, 3, lambda: now[0])
        def operation():
            attempts.append(now[0])
            if now[0] < 6:
                raise OSError("synthetic outage")
            return True
        for tick in range(10):
            now[0] = tick
            try:
                if policy == "breaker":
                    breaker.call(operation)
                else:
                    for attempt in range(3):
                        try:
                            operation()
                            break
                        except OSError:
                            if attempt == 2:
                                raise
                successes.append(tick)
            except RuntimeError as error:
                if str(error) != "circuit open":
                    raise
            except OSError:
                pass
        results[policy] = {"attempts": len(attempts), "success_ticks": successes}
    return results

def report():
    return {"python": platform.python_version(), "sqlite": sqlite3.sqlite_version,
            "system": platform.system(), "transfers": 100, "workers": 4,
            "load": run(100, 4), "outage": compare()}

if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
