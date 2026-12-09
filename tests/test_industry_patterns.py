import unittest
from lab.industry_patterns import Bulkhead, BoundedQueue, retry_delays, error_budget, normalize_event

class IndustryTests(unittest.TestCase):
    def test_retry(self):
        self.assertEqual(retry_delays(5,1,3),[1,2,3,3])
        with self.assertRaises(ValueError):
            retry_delays(100,1,3)
    def test_bulkhead(self):
        b=Bulkhead(1)
        with b.slot():
            with self.assertRaises(RuntimeError):
                with b.slot():
                    pass
        with b.slot():
            pass
    def test_budget(self):
        self.assertAlmostEqual(error_budget(1000,12,.99),-2)
    def test_event(self):
        e=dict(version=1,tenant="a",id="x",amount_minor=0)
        self.assertEqual(normalize_event(e),e)
        with self.assertRaises(ValueError):
            normalize_event(dict(e,amount_minor=True))
    def test_queue(self):
        q=BoundedQueue(1)
        q.put(1)
        with self.assertRaises(RuntimeError):
            q.put(2)
        self.assertEqual(q.get(),1)
