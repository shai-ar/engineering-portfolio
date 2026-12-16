"""Thread-safe circuit breaker with an injected monotonic clock."""
from math import isfinite
from threading import Lock


class Breaker:
    def __init__(self, threshold, cooldown, clock):
        if (type(threshold) is not int or threshold < 1
                or type(cooldown) not in (int, float) or cooldown <= 0
                or (type(cooldown) is float and not isfinite(cooldown))
                or not callable(clock)):
            raise ValueError("invalid policy")
        self.threshold, self.cooldown, self.clock = threshold, cooldown, clock
        self.failures = 0
        self.opened = None
        self._lock = Lock()
        self._probe = False
        self._generation = 0

    def call(self, operation):
        with self._lock:
            probe = self.opened is not None
            if probe:
                if self._probe or self.clock() - self.opened < self.cooldown:
                    raise RuntimeError("circuit open")
                self._probe = True
            generation = self._generation
        try:
            result = operation()
        except BaseException as error:
            with self._lock:
                if generation == self._generation:
                    if probe or isinstance(error, Exception):
                        self.failures += 1
                        if probe or self.failures >= self.threshold:
                            self.opened = self.clock()
                            self._generation += 1
                    if probe:
                        self._probe = False
            raise
        with self._lock:
            if generation == self._generation:
                self.failures = 0
                self.opened = None
                if probe:
                    self._probe = False
                    self._generation += 1
        return result
