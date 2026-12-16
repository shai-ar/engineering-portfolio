import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from lab.replay import accept, ReplayConflict

CHILD = '''
import json, os, sqlite3, sys
from unittest.mock import patch
from lab.replay import accept

class CrashConnection(sqlite3.Connection):
    def commit(self):
        if sys.argv[3] == 'before':
            os._exit(71)
        super().commit()
        os._exit(72)

connect = sqlite3.connect
with patch('lab.replay.sqlite3.connect', side_effect=lambda *a, **kw: connect(*a, factory=CrashConnection, **kw)):
    accept(sys.argv[1], json.loads(sys.argv[2]), tenant='a')
'''

class ReplayCrashTests(unittest.TestCase):
    def test_commit_boundary(self):
        event = dict(version=2, tenantId='a', eventId='e', customerId='c', amountMinor=123, currency='EUR')
        for phase, code, count in [('before', 71, 0), ('after', 72, 1)]:
            with self.subTest(phase=phase), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / 'ledger.db'
                child = subprocess.run([sys.executable, '-c', CHILD, str(path), json.dumps(event), phase], cwd=Path(__file__).resolve().parents[1], capture_output=True, timeout=15)
                self.assertEqual(child.returncode, code, child.stderr.decode())
                with sqlite3.connect(path) as db:
                    self.assertEqual(db.execute('SELECT count(*) FROM replay_events').fetchone()[0], count)
                self.assertEqual(accept(path, event, tenant='a'), phase == 'before')
                self.assertFalse(accept(path, event, tenant='a'))
                with self.assertRaises(ReplayConflict):
                    accept(path, dict(event, amountMinor=124), tenant='a')
                with sqlite3.connect(path) as db:
                    self.assertEqual(db.execute('SELECT amount FROM replay_events').fetchall(), [(123,)])
