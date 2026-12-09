"""Deterministic circuit breaker simulation; single-threaded, injected clock."""
class Breaker:
    def __init__(self, threshold, cooldown, clock):
        if threshold<1 or cooldown<=0: raise ValueError("invalid policy")
        self.threshold,self.cooldown,self.clock=threshold,cooldown,clock
        self.failures=0
        self.opened=None
    def call(self, operation):
        if self.opened is not None and self.clock()-self.opened<self.cooldown:
            raise RuntimeError("circuit open")
        try:
            result=operation()
        except Exception:
            self.failures+=1
            if self.failures>=self.threshold: self.opened=self.clock()
            raise
        self.failures=0
        self.opened=None
        return result
