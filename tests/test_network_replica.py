import unittest
from lab.network_replica import replica, exchange, replicate

class NetworkTests(unittest.TestCase):
    def test_disconnect_and_repair(self):
        with replica() as a, replica() as b:
            with replica() as c:
                self.assertEqual(replicate([a,b,c], {'version':1,'value':7}),3)
            update={'version':2,'value':9}
            self.assertEqual(replicate([a,b,c],update),2)
            with replica() as recovered:
                self.assertEqual(exchange(recovered)['version'],0)
                self.assertEqual(replicate([recovered],exchange(a)),1)
                self.assertEqual(exchange(recovered),update)
