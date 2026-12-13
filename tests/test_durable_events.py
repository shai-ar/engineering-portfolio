import subprocess, sys, tempfile, unittest
from pathlib import Path
from lab.durable_events import Store

class DurableTests(unittest.TestCase):
    def test_crash_before_ack(self):
        with tempfile.TemporaryDirectory() as d:
            path = str(Path(d)/'events.db')
            s = Store(path)
            try:
                s.order('order-1')
                child = subprocess.run([sys.executable, '-c', 'import os,sys; from lab.durable_events import Store; s=Store(sys.argv[1]); s.consume("order-1"); os._exit(73)', path], timeout=10)
                self.assertEqual(child.returncode, 73)
                self.assertEqual(s.pending(), ['order-1'])
                self.assertFalse(s.consume('order-1'))
                s.ack('order-1')
                self.assertEqual(s.pending(), [])
                self.assertEqual(s.db.execute('SELECT COUNT(*) FROM projection').fetchone()[0], 1)
            finally:
                s.close()
