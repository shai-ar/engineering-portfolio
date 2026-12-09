"""Local transactional messaging and concurrency reference."""
import sqlite3

class Store:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.executescript("CREATE TABLE IF NOT EXISTS orders(id TEXT PRIMARY KEY, version INTEGER NOT NULL); CREATE TABLE IF NOT EXISTS outbox(id TEXT PRIMARY KEY, payload TEXT NOT NULL); CREATE TABLE IF NOT EXISTS consumed(id TEXT PRIMARY KEY, payload TEXT NOT NULL);")
    def create(self,key,payload):
        with self.db:
            self.db.execute("INSERT INTO orders VALUES (?,0)",(key,))
            self.db.execute("INSERT INTO outbox VALUES (?,?)",(key,payload))
    def consume(self,key,payload):
        with self.db:
            cur=self.db.execute("INSERT OR IGNORE INTO consumed VALUES (?,?)",(key,payload))
            if cur.rowcount:
                return True
            if self.db.execute("SELECT payload FROM consumed WHERE id=?",(key,)).fetchone()[0]!=payload:
                raise ValueError("conflicting replay")
            return False
    def advance(self,key,version):
        with self.db:
            return self.db.execute("UPDATE orders SET version=version+1 WHERE id=? AND version=?",(key,version)).rowcount==1
    def close(self):
        self.db.close()

def saga(steps):
    completed=[]
    try:
        for action,undo in steps:
            action()
            completed.append(undo)
    except Exception:
        failures=[]
        for undo in reversed(completed):
            try:
                undo()
            except Exception as exc:
                failures.append(type(exc).__name__)
        if failures:
            raise RuntimeError("compensation incomplete") from None
        raise

class Cache:
    def __init__(self,clock,ttl,capacity=128):
        if not 0<ttl<86400 or type(capacity) is not int or capacity<1:
            raise ValueError("invalid limits")
        self.clock,self.ttl,self.capacity=clock,ttl,capacity
        self.entries={}
    def get(self,tenant,key,load):
        k=(tenant,key)
        now=self.clock()
        if k in self.entries and self.entries[k][0]>now:
            return self.entries[k][1]
        value=load()
        if k not in self.entries and len(self.entries)>=self.capacity:
            self.entries.pop(next(iter(self.entries)))
        self.entries[k]=(now+self.ttl,value)
        return value

def retry_or_dead_letter(attempt,max_attempts):
    if type(attempt) is not int or type(max_attempts) is not int or not 1<=attempt<=max_attempts:
        raise ValueError("invalid attempts")
    return "dead_letter" if attempt==max_attempts else "retry"
