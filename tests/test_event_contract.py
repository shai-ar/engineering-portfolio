import unittest
from lab.event_contract import normalize_event

class ContractTests(unittest.TestCase):
    def setUp(self):
        self.base = dict(tenantId='a', eventId='e', customerId='c', currency='EUR')

    def test_versions_equivalent(self):
        self.assertEqual(normalize_event(dict(self.base, version=1, amount='12.30'), tenant='a'), normalize_event(dict(self.base, version=2, amountMinor=1230), tenant='a'))

    def test_malformed(self):
        for fields in (dict(version=True, amount='1'), dict(version=3), dict(version=1, amount='1.001'), dict(version=2, amountMinor=True), dict(version=2, amountMinor=0), dict(version=2, amountMinor=1000000000000), dict(version=2, amountMinor=1, amount='1')):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                normalize_event(dict(self.base, **fields), tenant='a')

    def test_tenant_mismatch(self):
        with self.assertRaises(ValueError):
            normalize_event(dict(self.base, version=2, amountMinor=1), tenant='b')

    def test_tenant_identity(self):
        a = normalize_event(dict(self.base, version=2, amountMinor=1), tenant='a')
        b = normalize_event(dict(self.base, tenantId='b', version=2, amountMinor=1), tenant='b')
        self.assertNotEqual(a, b)

if __name__ == '__main__':
    unittest.main()
