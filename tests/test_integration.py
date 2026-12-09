import unittest
from lab.integration import normalize, retryable

class IntegrationTests(unittest.TestCase):
    def test_mapping(self):
        order=normalize(dict(eventId="e1",customerId="c1",currency="EUR",amount="12.34"))
        self.assertEqual(order.amount_minor,1234)
    def test_invalid_amount(self):
        for amount in ("NaN","1.001","-1","1e9",1.2):
            with self.subTest(amount=amount), self.assertRaises(ValueError):
                normalize(dict(eventId="e1",customerId="c1",currency="EUR",amount=amount))
    def test_retry(self):
        self.assertTrue(retryable(503))
        self.assertFalse(retryable(401))
