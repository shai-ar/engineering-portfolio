"""SQLite transactional outbox and idempotent consumer across processes."""
import sqlite3

class Store:
    def __init__(self, path):
        self.db = sqlite3.connect(path, timeout=5)
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.executescript('''CREATE TABLE IF NOT EXISTS orders(id TEXT PRIMARY KEY);
        CREATE TABLE IF NOT EXISTS outbox(id TEXT PRIMARY KEY, sent INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS inbox(id TEXT PRIMARY KEY);
        CREATE TABLE IF NOT EXISTS projection(id TEXT PRIMARY KEY);''')
    def order(self, key):
        with self.db:
            self.db.execute('INSERT INTO orders VALUES (?)', (key,))
            self.db.execute('INSERT INTO outbox(id) VALUES (?)', (key,))
    def pending(self):
        return [r[0] for r in self.db.execute('SELECT id FROM outbox WHERE sent=0 ORDER BY id')]
    def consume(self, key):
        with self.db:
            if not self.db.execute('INSERT OR IGNORE INTO inbox VALUES (?)', (key,)).rowcount:
                return False
            self.db.execute('INSERT INTO projection VALUES (?)', (key,))
            return True
    def ack(self, key):
        with self.db:
            self.db.execute('UPDATE outbox SET sent=1 WHERE id=?', (key,))
    def close(self):
        self.db.close()
