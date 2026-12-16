"""Synthetic API policy adapted from shai-ar/api-security-engineering.

See docs/security-cases.md for provenance and the single-process trust boundary.
"""
from math import isfinite
from threading import Lock

from lab.appsec import Principal, authorize_object


def authorize(tenant, subject, scopes, record, action):
    """Allow only documented operations on an owned record."""
    if action not in ("read", "write") or not isinstance(scopes, (set, frozenset, list, tuple)):
        return False
    return authorize_object(Principal(tenant, subject, frozenset(scopes)), record, action)


class Bucket:
    """One local quota. Supply a monotonic clock in seconds."""

    def __init__(self, capacity, rate, clock):
        if not isfinite(capacity) or capacity < 1 or not isfinite(rate) or rate <= 0:
            raise ValueError("invalid limits")
        self.capacity = capacity
        self.rate = rate
        self.clock = clock
        self.tokens = capacity
        self.last = self._sample()
        self._lock = Lock()

    def _sample(self):
        value = self.clock()
        if not isfinite(value):
            raise ValueError("invalid clock")
        return value

    def allow(self):
        with self._lock:
            now = max(self.last, self._sample())
            refill = (now - self.last) * self.rate
            self.tokens = min(self.capacity, self.tokens + refill)
            self.last = now
            if self.tokens < 1:
                return False
            self.tokens -= 1
            return True
