import unittest
from lab.transaction_patterns import Store,saga,Cache,retry_or_dead_letter

class Patterns(unittest.TestCase):
    def test_outbox(self):
        s=Store(":memory:")
        self.addCleanup(s.close)
        s.create("a","event")
        self.assertEqual(s.db.execute("SELECT payload FROM outbox").fetchone(),("event",))
        with self.assertRaises(Exception):
            s.create("a","other")
        self.assertEqual(s.db.execute("SELECT count(*) FROM orders").fetchone(),(1,))
    def test_consumer(self):
        s=Store(":memory:")
        self.addCleanup(s.close)
        self.assertTrue(s.consume("a","x"))
        self.assertFalse(s.consume("a","x"))
        with self.assertRaises(ValueError):
            s.consume("a","y")
    def test_version(self):
        s=Store(":memory:")
        self.addCleanup(s.close)
        s.create("a","x")
        self.assertTrue(s.advance("a",0))
        self.assertFalse(s.advance("a",0))
    def test_saga(self):
        seen=[]
        def fail():
            raise ValueError("failure")
        with self.assertRaises(ValueError):
            saga([(lambda:seen.append("do"),lambda:seen.append("undo")),(fail,lambda:None)])
        self.assertEqual(seen,["do","undo"])
    def test_cache(self):
        now=[0]
        c=Cache(lambda:now[0],2)
        self.assertEqual(c.get("a","x",lambda:1),1)
        self.assertEqual(c.get("b","x",lambda:2),2)
        now[0]=3
        self.assertEqual(c.get("a","x",lambda:3),3)
    def test_dead_letter(self):
        self.assertEqual(retry_or_dead_letter(2,3),"retry")
        self.assertEqual(retry_or_dead_letter(3,3),"dead_letter")
