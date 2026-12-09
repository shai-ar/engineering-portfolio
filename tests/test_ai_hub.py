import unittest
from ai_lab.hub import Hub,Task
class HubTests(unittest.TestCase):
    def test_team(self):
        h=Hub({"a":lambda t:t.query,"b":lambda t:42},{("t","d"):{"a","b"}})
        self.assertEqual(h.run(Task("t","d","q"),["a","b"])["b"]["output"],42)
    def test_denial(self):
        h=Hub({"a":lambda t:1},{("t","d"):{"a"}})
        with self.assertRaises(PermissionError): h.run(Task("other","d","q"),["a"])
    def test_failure(self):
        def fail(t): raise RuntimeError("private detail")
        h=Hub({"a":fail},{("t","d"):{"a"}})
        self.assertEqual(h.run(Task("t","d","q"),["a"]),{"a":{"status":"error"}})
