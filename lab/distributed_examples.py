"""Deterministic teaching models, not production distributed protocols."""
from dataclasses import dataclass
from collections import deque

@dataclass
class Replica:
    version: tuple = (0, '')
    value: int = 0

class Cluster:
    def __init__(self):
        self.nodes = [Replica() for _ in range(3)]
        self.clock = 0
    def write(self, node, value, reachable, policy='CP'):
        group = set(reachable)
        if node not in group or not group <= {0,1,2} or policy not in ('CP','AP'):
            raise ValueError('invalid topology or policy')
        if policy == 'CP' and len(group) < 2:
            return False
        self.clock += 1
        for i in group:
            self.nodes[i] = Replica((self.clock,str(node)),value)
        return True
    def read(self, node, reachable, policy='CP'):
        group = set(reachable)
        if node not in group or not group <= {0,1,2} or policy not in ('CP','AP'):
            raise ValueError('invalid topology or policy')
        if policy == 'CP' and len(group) < 2:
            raise RuntimeError('quorum unavailable')
        return max((self.nodes[i] for i in group),key=lambda r:r.version).value if policy=='CP' else self.nodes[node].value
    def heal(self):
        latest=max(self.nodes,key=lambda r:r.version)
        self.nodes=[Replica(latest.version,latest.value) for _ in self.nodes]

def latency_model(delays, quorum):
    if not 1 <= quorum <= len(delays) or any(d<0 for d in delays):
        raise ValueError('invalid delays or quorum')
    return sorted(delays)[quorum-1]

def retry(operation, attempts, sleep, jitter=lambda:0):
    if not 1 <= attempts <= 10: raise ValueError('attempts')
    for i in range(attempts):
        try: return operation()
        except TimeoutError:
            if i+1==attempts: raise
            sleep(min(8,2**i)+jitter())

class Outbox:
    def __init__(self):
        self.pending=deque(); self.dead=[]; self.seen=set()
    def publish(self,key,value): self.pending.append((key,value))
    def deliver(self,handler):
        key,value=self.pending.popleft()
        if key in self.seen: return False
        try: handler(value)
        except ValueError: self.dead.append((key,value)); return False
        self.seen.add(key); return True

class Saga:
    def run(self,steps):
        undo=[]
        try:
            for action,compensate in steps:
                action(); undo.append(compensate)
        except Exception:
            for compensate in reversed(undo): compensate()
            raise

class Bulkhead:
    def __init__(self,capacity):
        if capacity<1: raise ValueError('capacity')
        self.capacity=capacity; self.queue=deque()
    def offer(self,item):
        if len(self.queue)>=self.capacity: return False
        self.queue.append(item); return True

def error_budget(total, failed, target):
    if total<=0 or not 0<=failed<=total or not 0<=target<=1: raise ValueError('invalid SLO')
    return total*(1-target)-failed
