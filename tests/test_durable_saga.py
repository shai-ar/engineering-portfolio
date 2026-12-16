import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from lab.durable_saga import Saga

class SagaTests(unittest.TestCase):
    def test_restart_replay_compensation(self):
        with TemporaryDirectory() as directory:
            path=Path(directory)/'saga.db'
            db=sqlite3.connect(Path(directory)/'participant.db')
            db.execute('CREATE TABLE commands (id TEXT PRIMARY KEY)')
            db.commit()
            def participant(command):
                key,phase,step=command
                if phase=='forward' and step==1: return False
                with db:
                    db.execute('INSERT OR IGNORE INTO commands VALUES (?)',(repr(command),))
                return True
            saga=Saga(path)
            saga.start('order')
            def interrupted(command):
                participant(command)
                raise TimeoutError('response lost after participant commit')
            with self.assertRaises(TimeoutError): saga.advance('order',interrupted)
            saga.close()
            saga=Saga(path)
            try:
                self.assertEqual(saga.state('order'),('forward',0))
                self.assertEqual(saga.advance('order',participant),'forward')
                self.assertEqual(saga.advance('order',participant),'reverse')
                self.assertEqual(saga.advance('order',participant),'compensated')
                self.assertEqual(saga.advance('order',participant),'compensated')
                self.assertEqual(db.execute('SELECT COUNT(*) FROM commands').fetchone()[0],2)
            finally:
                saga.close(); db.close()
    def test_success(self):
        with TemporaryDirectory() as directory:
            saga=Saga(Path(directory)/'saga.db')
            try:
                saga.start('order')
                self.assertEqual(saga.advance('order',lambda _:True),'forward')
                self.assertEqual(saga.advance('order',lambda _:True),'completed')
            finally: saga.close()
