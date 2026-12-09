import unittest
from lab.algorithms import shortest_paths, Fenwick, LRU
from lab.ledger import Ledger
from lab.retrieval import search

class LabTests(unittest.TestCase):
    def test_graph(self):
        self.assertEqual(shortest_paths({"a":[("b",5),("c",1)],"c":[("b",1)]},"a")["b"],2)
        with self.assertRaises(ValueError):
            shortest_paths({"a":[("b",-1)]},"a")
    def test_fenwick(self):
        f=Fenwick(5)
        values=[3,-1,4,0,2]
        for i,v in enumerate(values): f.add(i,v)
        for i in range(6): self.assertEqual(f.prefix(i),sum(values[:i]))
        with self.assertRaises(IndexError): f.add(-1,1)
    def test_lru(self):
        c=LRU(2)
        c.put("a",1); c.put("b",2); c.get("a"); c.put("c",3)
        with self.assertRaises(KeyError): c.get("b")
    def test_ledger(self):
        l=Ledger(":memory:")
        self.addCleanup(l.close)
        self.assertTrue(l.transfer("1","a","b",100))
        self.assertFalse(l.transfer("1","a","b",100))
        with self.assertRaises(ValueError): l.transfer("1","a","b",200)
        self.assertEqual(l.balance("a"),-100)
        self.assertEqual(l.balance("a")+l.balance("b"),0)
    def test_retrieval(self):
        docs=[("a","1","secure cache"),("b","2","secure cache"),("a","3","database")]
        self.assertEqual([i for i,_ in search(docs,"a","cache")],["1"])
        self.assertEqual(search(docs,"c","cache"),[])
