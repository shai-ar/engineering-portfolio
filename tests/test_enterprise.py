import tempfile
import unittest
from pathlib import Path
from lab.enterprise import Enterprise,Principal,demo

class EnterpriseTests(unittest.TestCase):
    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"enterprise.db"
            p=Principal("a",frozenset({"order:write","event:process","search:read"}))
            event=dict(version=1,tenant="a",id="1",amount_minor=2500)
            a=Enterprise(path)
            try:
                self.assertTrue(a.submit(p,event))
                self.assertFalse(a.submit(p,event))
                with self.assertRaises(ValueError):
                    a.submit(p,dict(event,amount_minor=1))
                with self.assertRaises(RuntimeError):
                    a.process(p,fail=True)
                self.assertEqual(a.investigate(p)["postings"],0)
            finally:
                a.close()
            a=Enterprise(path)
            try:
                self.assertTrue(a.process(p))
                self.assertFalse(a.process(p))
                self.assertEqual(a.investigate(p),dict(orders=1,pending=0,postings=2,net_minor=0,review_required=False,deployment_authorized=False))
                other=Principal("b",p.scopes)
                self.assertEqual(a.investigate(other)["orders"],0)
                with self.assertRaises(PermissionError):
                    a.submit(other,event)
                with self.assertRaises(PermissionError):
                    a.investigate(Principal("a",frozenset()))
                with self.assertRaises(PermissionError):
                    a.process(Principal("a",frozenset()))
            finally:
                a.close()
    def test_demo(self):
        self.assertFalse(demo()["investigation"]["review_required"])
