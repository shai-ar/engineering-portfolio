import unittest
from lab.approvals import Approvals
from lab.findings import normalize
class AdvancedSecurity(unittest.TestCase):
    def test_approval(self):
        a=Approvals(":memory:")
        self.addCleanup(a.close)
        k=a.issue("u","t","cancel","b")
        self.assertFalse(a.consume(k,"v","t","cancel","b"))
        self.assertFalse(a.consume(k,"u","t","cancel","other"))
        self.assertTrue(a.consume(k,"u","t","cancel","b"))
        self.assertFalse(a.consume(k,"u","t","cancel","b"))
    def test_findings(self):
        r={"ruleId":"x","level":"error"}
        f=normalize({"runs":[{"results":[r,r]}]})
        self.assertEqual(len(f),1)
        self.assertEqual(f[0]["priority"],"high")
