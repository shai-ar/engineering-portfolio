import json
import unittest
from distributed.collect_spans import collect

class CollectorTests(unittest.TestCase):
    def test_collection(self):
        root = dict(trace_id="a", span_id="b", parent_id=None)
        child = dict(trace_id="a", span_id="c", parent_id="b")
        orphan = dict(trace_id="d", span_id="e", parent_id="f")
        lines = ["span="+json.dumps(r) for r in (child,root,child,orphan)]
        result = collect(lines+["span=invalid"])
        self.assertEqual(len(result["a"]["spans"]),2)
        self.assertEqual(result["a"]["missing_parents"],[])
        self.assertEqual(result["d"]["missing_parents"],["f"])
