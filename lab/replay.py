"""Durable canonical event ledger; acceptance is the only atomic effect."""
import sqlite3
from .event_contract import normalize_event

class ReplayConflict(ValueError):
    pass

def accept(path, payload, *, tenant):
    event = normalize_event(payload, tenant=tenant)
    values = (event.tenant, event.event_id, event.customer_id, event.amount_minor, event.currency)
    db = sqlite3.connect(path, timeout=5, isolation_level=None)
    try:
        db.execute('CREATE TABLE IF NOT EXISTS replay_events (tenant TEXT NOT NULL, event_id TEXT NOT NULL, customer TEXT NOT NULL, amount INTEGER NOT NULL, currency TEXT NOT NULL, PRIMARY KEY (tenant,event_id))')
        db.execute('BEGIN IMMEDIATE')
        row = db.execute('SELECT customer, amount, currency FROM replay_events WHERE tenant=? AND event_id=?', values[:2]).fetchone()
        if row is not None and row != values[2:]:
            raise ReplayConflict('event identity reused with different content')
        if row is None:
            db.execute('INSERT INTO replay_events VALUES (?,?,?,?,?)', values)
        db.commit()
        return row is None
    finally:
        db.close()
