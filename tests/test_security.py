import unittest
from lab.appsec import Principal, authorize_object, render_text, allowed_destination, redact
from lab.ai_security import authorize_tool, budget_ok

class SecurityTests(unittest.TestCase):
    def test_bola(self):
        p=Principal("a","u",frozenset({"booking:read"}))
        self.assertTrue(authorize_object(p,{"tenant":"a","owner":"u"},"booking:read"))
        for r in ({"tenant":"b","owner":"u"},{"tenant":"a","owner":"v"},{}):
            self.assertFalse(authorize_object(p,r,"booking:read"))
        self.assertFalse(authorize_object(p,{"tenant":"a","owner":"u"},"booking:write"))
    def test_xss(self):
        self.assertEqual(render_text("<script>"),"&lt;script&gt;")
    def test_destination(self):
        for u in ("http://api.example.com","https://api.example.com.evil.test","https://api.example.com@evil.test","https://api.example.com:444"):
            self.assertFalse(allowed_destination(u,{"api.example.com"}))
        self.assertTrue(allowed_destination("https://api.example.com/v1",{"api.example.com"}))
    def test_redact(self):
        self.assertEqual(redact("Bearer synthetic.token"),"Bearer [REDACTED]")
    def test_agency(self):
        p={"tool":"cancel_booking","args":{"booking_id":"b1"},"request_id":"r1"}
        self.assertFalse(authorize_tool(p,{"booking:cancel"}).allowed)
        self.assertTrue(authorize_tool(p,{"booking:cancel"},{("r1","cancel_booking","b1")}).allowed)
        self.assertFalse(authorize_tool(p,set(),{("r1","cancel_booking","b1")}).allowed)
        p["args"]["booking_id"]="b2"
        self.assertFalse(authorize_tool(p,{"booking:cancel"},{("r1","cancel_booking","b1")}).allowed)
    def test_budget(self):
        self.assertTrue(budget_ok(100,100,1))
        self.assertFalse(budget_ok(100,100,5))
        self.assertFalse(budget_ok(-1,0,0))
