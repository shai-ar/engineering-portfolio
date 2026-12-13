import unittest
from lab.distributed_examples import Cluster, latency_model, retry, Outbox, Saga, Bulkhead, error_budget

class Examples(unittest.TestCase):
    def test_cap(self):
        c=Cluster(); self.assertTrue(c.write(0,7,[0,1])); self.assertFalse(c.write(2,8,[2])); self.assertRaises(RuntimeError,c.read,2,[2]); self.assertEqual(c.read(2,[2],'AP'),0)
    def test_pacelc(self): self.assertEqual(latency_model([2,10,30],2),10)
    def test_quorum_loss(self):
        c=Cluster(); self.assertFalse(c.write(0,1,[0])); self.assertTrue(c.write(1,2,[1,2])); self.assertEqual(c.read(1,[1,2]),2)
    def test_convergence(self):
        c=Cluster(); c.write(0,1,[0],'AP'); c.write(2,2,[2],'AP'); c.heal(); self.assertEqual([n.value for n in c.nodes],[2,2,2])
    def test_retry(self):
        calls=[]; waits=[]
        def op():
            calls.append(1)
            if len(calls)<3: raise TimeoutError()
            return 7
        self.assertEqual(retry(op,3,waits.append),7); self.assertEqual(waits,[1,2])
    def test_outbox(self):
        o=Outbox(); seen=[]; o.publish('a',1); o.publish('a',1); self.assertTrue(o.deliver(seen.append)); self.assertFalse(o.deliver(seen.append)); self.assertEqual(seen,[1]); o.publish('b',2)
        def bad(v): raise ValueError()
        self.assertFalse(o.deliver(bad)); self.assertEqual(o.dead,[('b',2)])
    def test_saga(self):
        state=[]
        def fail(): raise ValueError()
        with self.assertRaises(ValueError): Saga().run([(lambda:state.append(1),state.pop),(fail,lambda:None)])
        self.assertEqual(state,[])
    def test_bulkhead(self):
        b=Bulkhead(1); self.assertTrue(b.offer(1)); self.assertFalse(b.offer(2)); self.assertAlmostEqual(error_budget(1000,5,.99),5)
    def test_order_flow(self):
        orders=[]; payments=[]; o=Outbox(); Saga().run([(lambda:orders.append('o'),orders.pop),(lambda:payments.append('o'),payments.pop)]); o.publish('o','paid'); events=[]; o.deliver(events.append); self.assertEqual((orders,payments,events),(['o'],['o'],['paid']))
