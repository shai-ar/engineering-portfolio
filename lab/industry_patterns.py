"""Small, offline enterprise pattern primitives; not production infrastructure."""
from collections import deque
from contextlib import contextmanager
from threading import BoundedSemaphore
import math

def retry_delays(attempts, base, cap):
    if type(attempts) is not int or not 1 <= attempts <= 32 or not 0 < base <= cap or not math.isfinite(cap):
        raise ValueError("invalid retry policy")
    return [min(cap, base * 2**i) for i in range(attempts-1)]

class Bulkhead:
    def __init__(self, capacity):
        if type(capacity) is not int or capacity < 1:
            raise ValueError("capacity")
        self.pool = BoundedSemaphore(capacity)
    @contextmanager
    def slot(self):
        if not self.pool.acquire(blocking=False):
            raise RuntimeError("capacity exhausted")
        try:
            yield
        finally:
            self.pool.release()

def error_budget(total, failed, target):
    if type(total) is not int or type(failed) is not int or not 0 <= failed <= total or not 0 < target < 1:
        raise ValueError("invalid SLO inputs")
    return total * (1-target) - failed

def normalize_event(event):
    if type(event) is not dict or set(event) != {"version","tenant","id","amount_minor"}:
        raise ValueError("event shape")
    if type(event["version"]) is not int or event["version"] != 1 or type(event["amount_minor"]) is not int or event["amount_minor"] < 0:
        raise ValueError("event values")
    if any(type(event[k]) is not str or not 1 <= len(event[k]) <= 128 for k in ("tenant","id")):
        raise ValueError("identity")
    return dict(event)

class BoundedQueue:
    def __init__(self, capacity):
        if type(capacity) is not int or capacity < 1:
            raise ValueError("capacity")
        self.capacity = capacity
        self.items = deque()
    def put(self, item):
        if len(self.items) >= self.capacity:
            raise RuntimeError("queue full")
        self.items.append(item)
    def get(self):
        return self.items.popleft()
