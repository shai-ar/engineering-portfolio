"""Synthetic recovery probe timeline; no network or wall-clock sleeps."""
import json
from .resilience import Breaker

def run():
    now = 0
    breaker = Breaker(1, 3, lambda: now)
    events = []
    for now in range(8):
        def backend():
            if now < 5:
                raise OSError("outage")
            return "ok"
        try:
            breaker.call(backend)
            outcome = "success"
        except OSError:
            outcome = "backend_failure"
        except RuntimeError as exc:
            if str(exc) != "circuit open":
                raise
            outcome = "rejected"
        events.append({"tick": now, "outcome": outcome})
    return events

if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
