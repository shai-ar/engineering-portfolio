"""Check the offline publication against the Markdown archive."""
import unittest

from scripts.build_archive import build


class ArchiveTests(unittest.TestCase):
    def test_publication(self):
        page = build()
        self.assertEqual(page.count("<article "), 90)
        self.assertEqual(page.count("<dt>Observed result</dt>"), 2)
        self.assertIn("004-spec-driven-delivery/README.md", page)
        self.assertEqual(page.count("<dt>Acceptance check</dt>"), 88)
        for number in range(1, 91):
            self.assertEqual(page.count(f'id="case-{number:03}"'), 1)
