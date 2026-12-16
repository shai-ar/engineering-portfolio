"""Synthetic regression cases adapted from shai-ar/appsec-engineering-lab."""
import unittest

from lab.appsec import Principal, authorize_object
from lab.document_security import allowed_origin, can_read, render_title


class DocumentSecurityTests(unittest.TestCase):
    def test_isolation(self):
        record = {"tenant": "a", "owner": "u"}
        self.assertTrue(can_read("a", "u", record))
        for tenant, subject in (("b", "u"), ("a", "v"), ("", "u"), ("a", "")):
            with self.subTest(tenant=tenant, subject=subject):
                self.assertFalse(can_read(tenant, subject, record))
        self.assertFalse(can_read("a", "u", {}))

    def test_scope_is_independent_of_ownership(self):
        record = {"tenant": "a", "owner": "u"}
        for scopes, expected in (([], False), (["document:read"], True)):
            principal = Principal("a", "u", frozenset(scopes))
            self.assertEqual(authorize_object(principal, record, "document:read"), expected)

    def test_encoding(self):
        self.assertEqual(render_title("Report"), "<h1>Report</h1>")
        self.assertEqual(render_title("<script>"), "<h1>&lt;script&gt;</h1>")
        self.assertEqual(render_title("A & B"), "<h1>A &amp; B</h1>")

    def test_origin(self):
        self.assertTrue(allowed_origin("https://api.example.com/x"))
        self.assertTrue(allowed_origin("https://api.example.com:443/x"))
        for url in ("http://api.example.com", "https://api.example.com.evil.test",
                    "https://u@api.example.com", "https://api.example.com:444",
                    "https://api.example.com:invalid", "https://api.example.com/a b"):
            with self.subTest(url=url):
                self.assertFalse(allowed_origin(url))
