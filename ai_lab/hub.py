"""Offline hub-and-spoke orchestration baseline; agents are injectable callables."""
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor, wait
@dataclass(frozen=True)
class Task:
    tenant: str
    domain: str
    query: str

class Hub:
    def __init__(self, spokes, permissions, workers=4):
        if not 1<=workers<=16: raise ValueError("invalid worker count")
        self.spokes=dict(spokes)
        self.permissions={k:frozenset(v) for k,v in permissions.items()}
        self.workers=workers
    def run(self, task, roles, timeout=2):
        roles=tuple(dict.fromkeys(roles))
        if not task.tenant or not 0<len(task.query)<=4096 or not 0<timeout<=30 or len(roles)>16:
            raise ValueError("invalid task")
        if any(r not in self.permissions.get((task.tenant,task.domain),()) or r not in self.spokes for r in roles):
            raise PermissionError("spoke not authorized")
        pool=ThreadPoolExecutor(max_workers=self.workers)
        futures={pool.submit(self.spokes[r],task):r for r in roles}
        try:
            done,pending=wait(futures,timeout=timeout)
            result={}
            for f in done:
                try: result[futures[f]]={"status":"ok","output":f.result()}
                except Exception: result[futures[f]]={"status":"error"}
            for f in pending:
                f.cancel()
                result[futures[f]]={"status":"timeout"}
            return result
        finally:
            pool.shutdown(wait=False,cancel_futures=True)
