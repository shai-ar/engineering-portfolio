import json
import unittest
from distributed.spans import span

class SpanTests(unittest.TestCase):
    def test_hierarchy_and_error(self):
        with self.assertLogs("portfolio.spans", level="INFO") as logs:
            with span("request", "a"*32) as root:
                with self.assertRaises(ValueError):
                    with span("projection", "a"*32, root):
                        raise ValueError("fixture")
        child, parent = [json.loads(line.split("span=",1)[1]) for line in logs.output]
        self.assertEqual(child["parent_id"], parent["span_id"])
        self.assertEqual(child["trace_id"], parent["trace_id"])
        self.assertEqual(child["status"], "error")
        self.assertEqual(parent["status"], "ok")
        self.assertGreaterEqual(child["duration_ns"], 0)
