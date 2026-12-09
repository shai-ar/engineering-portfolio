"""Atomic, identity-bound, expiring approval consumption."""
import sqlite3
import time
import secrets
class Approvals:
    def __init__(self,path):
        self.db=sqlite3.connect(path,isolation_level=None)
        self.db.execute("CREATE TABLE IF NOT EXISTS approvals (id TEXT PRIMARY KEY, actor TEXT, tenant TEXT, tool TEXT, target TEXT, expires REAL)")
    def issue(self,actor,tenant,tool,target,ttl=60):
        if not 0<ttl<=300 or not all(isinstance(v,str) and v for v in (actor,tenant,tool,target)):
            raise ValueError("invalid approval")
        key=secrets.token_urlsafe(32)
        self.db.execute("INSERT INTO approvals VALUES (?,?,?,?,?,?)",(key,actor,tenant,tool,target,time.time()+ttl))
        return key
    def consume(self,key,actor,tenant,tool,target):
        return self.db.execute("DELETE FROM approvals WHERE id=? AND actor=? AND tenant=? AND tool=? AND target=? AND expires>?",(key,actor,tenant,tool,target,time.time())).rowcount==1
    def close(self):
        self.db.close()
