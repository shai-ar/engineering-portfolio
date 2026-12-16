import subprocess
import sys
import unittest
from contextlib import contextmanager
from tempfile import TemporaryDirectory
from pathlib import Path
from lab.network_replica import exchange, replicate

@contextmanager
def process(path):
    child=subprocess.Popen([sys.executable,'-m','lab.persistent_replica',str(path)],stdout=subprocess.PIPE,text=True)
    try:
        port=int(child.stdout.readline())
        yield port,child
    finally:
        if child.poll() is None: child.kill()
        child.wait(timeout=5)
        child.stdout.close()

class PersistentReplicaTests(unittest.TestCase):
    def test_crash_restart_repair(self):
        with TemporaryDirectory() as directory:
            paths=[Path(directory)/str(i) for i in range(3)]
            with process(paths[0]) as (a,_), process(paths[1]) as (b,_):
                with process(paths[2]) as (c,child):
                    self.assertEqual(replicate([a,b,c],{'version':1,'value':7}),3)
                    child.kill(); child.wait(timeout=5)
                    self.assertEqual(replicate([a,b,c],{'version':2,'value':9}),2)
                with process(paths[2]) as (restarted,_):
                    self.assertEqual(exchange(restarted),{'version':1,'value':7})
                    self.assertEqual(replicate([restarted],exchange(a)),1)
                    self.assertEqual(exchange(restarted),{'version':2,'value':9})
                    self.assertEqual(exchange(restarted,{'version':1,'value':0}),{'version':2,'value':9})
                    with self.assertRaises(ValueError):
                        exchange(restarted,{'version':2,'value':0})
