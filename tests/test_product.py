import unittest
from lab.rating import rate,Tier
from lab.resilience import Breaker
class ProductTests(unittest.TestCase):
    def test_tariff(self):
        tiers=[Tier(100,2),Tier(200,1)]
        for units,expected in [(0,0),(100,200),(150,250),(250,450)]:
            self.assertEqual(rate(units,tiers,3),expected)
    def test_invalid_tariff(self):
        with self.assertRaises(ValueError): rate(10,[Tier(5,1),Tier(4,2)],3)
    def test_recovery(self):
        now=[0]
        b=Breaker(2,10,lambda:now[0])
        def fail(): raise OSError("synthetic outage")
        for _ in range(2):
            with self.assertRaises(OSError): b.call(fail)
        with self.assertRaises(RuntimeError): b.call(lambda:1)
        now[0]=10
        self.assertEqual(b.call(lambda:1),1)
