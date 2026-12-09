"""Offline order-to-cash reference: trusted tenant context, atomic outbox and projection."""
import json
import sqlite3
from dataclasses import dataclass
from lab.industry_patterns import normalize_event, Bulkhead, retry_delays, error_budget
from lab.ai_security import authorize_tool, budget_ok

@dataclass(frozen=True)
class Principal:
    tenant: str
    scopes: frozenset

class Enterprise:
    def __init__(self,path):
        self.db=sqlite3.connect(path,timeout=5)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS orders(tenant TEXT,id TEXT,amount INTEGER,PRIMARY KEY(tenant,id));
        CREATE TABLE IF NOT EXISTS events(tenant TEXT,id TEXT,payload TEXT,done INTEGER DEFAULT 0,PRIMARY KEY(tenant,id));
        CREATE TABLE IF NOT EXISTS postings(tenant TEXT,id TEXT,account TEXT,amount INTEGER,PRIMARY KEY(tenant,id,account));
        """)
        self.bulkhead=Bulkhead(1)
    def submit(self,principal,event):
        e=normalize_event(event)
        if principal.tenant!=e["tenant"] or "order:write" not in principal.scopes:
            raise PermissionError("order denied")
        if not 0<e["amount_minor"]<=10**12:
            raise ValueError("amount")
        key=(e["tenant"],e["id"])
        payload=json.dumps(e,sort_keys=True)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            old=self.db.execute("SELECT payload FROM events WHERE tenant=? AND id=?",key).fetchone()
            if old:
                if old[0]!=payload:
                    raise ValueError("conflicting replay")
                return False
            self.db.execute("INSERT INTO orders VALUES (?,?,?)",(*key,e["amount_minor"]))
            self.db.execute("INSERT INTO events(tenant,id,payload) VALUES (?,?,?)",(*key,payload))
            return True
    def process(self,principal,fail=False):
        if "event:process" not in principal.scopes:
            raise PermissionError("worker denied")
        with self.bulkhead.slot(),self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row=self.db.execute("SELECT id,payload FROM events WHERE tenant=? AND done=0 ORDER BY id LIMIT 1",(principal.tenant,)).fetchone()
            if not row:
                return False
            key=(principal.tenant,row[0])
            amount=json.loads(row[1])["amount_minor"]
            self.db.executemany("INSERT INTO postings VALUES (?,?,?,?)",[(*key,"receivable",amount),(*key,"revenue",-amount)])
            if fail:
                raise RuntimeError("synthetic interruption")
            self.db.execute("UPDATE events SET done=1 WHERE tenant=? AND id=?",key)
            return True
    def investigate(self,principal):
        proposal={"tool":"search","args":{"query":"revenue reconciliation"},"request_id":"local"}
        if not authorize_tool(proposal,principal.scopes).allowed or not budget_ok(100,100,1):
            raise PermissionError("investigation denied")
        with self.db:
            self.db.execute("BEGIN")
            orders,pending=self.db.execute("SELECT count(*),COALESCE(sum(1-done),0) FROM events WHERE tenant=?",(principal.tenant,)).fetchone()
            count,net=self.db.execute("SELECT count(*),COALESCE(sum(amount),0) FROM postings WHERE tenant=?",(principal.tenant,)).fetchone()
        return {"orders":orders,"pending":pending,"postings":count,"net_minor":net,"review_required":bool(pending or net or count!=2*orders),"deployment_authorized":False}
    def close(self):
        self.db.close()

def demo():
    app=Enterprise(":memory:")
    p=Principal("synthetic",frozenset({"order:write","event:process","search:read"}))
    try:
        app.submit(p,dict(version=1,tenant=p.tenant,id="order-1",amount_minor=2500))
        try:
            app.process(p,fail=True)
        except RuntimeError:
            pass
        delays=retry_delays(3,1,4)
        app.process(p)
        return {"investigation":app.investigate(p),"retry_plan_seconds":delays,"illustrative_error_budget":error_budget(1000,1,.99)}
    finally:
        app.close()

if __name__=="__main__":
    print(json.dumps(demo(),sort_keys=True))
