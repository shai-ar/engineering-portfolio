"""Durable saga coordinator with idempotent command identities.

External participants must deduplicate command IDs transactionally.
Single coordinator; no distributed transaction guarantee.
"""
import sqlite3

class Saga:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS saga (id TEXT PRIMARY KEY, phase TEXT NOT NULL, step INTEGER NOT NULL)")
        self.db.commit()
    def start(self,key):
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO saga VALUES (?, 'forward', 0)",(key,))
    def state(self,key):
        row=self.db.execute("SELECT phase,step FROM saga WHERE id=?",(key,)).fetchone()
        if row is None: raise KeyError(key)
        return row
    def advance(self,key,participant):
        phase,step=self.state(key)
        if phase in ('completed','compensated'): return phase
        command=(key,phase,step)
        accepted=participant(command)
        if type(accepted) is not bool: raise ValueError('participant must return boolean')
        if phase=='forward':
            if accepted:
                next_state=('completed',2) if step==1 else ('forward',step+1)
            else:
                next_state=('compensated',0) if step==0 else ('reverse',step-1)
        elif not accepted:
            return phase
        else:
            next_state=('compensated',0) if step==0 else ('reverse',step-1)
        with self.db:
            cursor=self.db.execute("UPDATE saga SET phase=?,step=? WHERE id=? AND phase=? AND step=?",(*next_state,key,phase,step))
            if cursor.rowcount!=1: raise RuntimeError('concurrent transition')
        return next_state[0]
    def close(self): self.db.close()
