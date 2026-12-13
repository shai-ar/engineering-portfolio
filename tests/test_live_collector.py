import json
import unittest
from distributed.live_collector import decode

class LiveCollectorTests(unittest.TestCase):
    def test_validation(self):
        record=dict(trace_id="a"*32,span_id="b"*16,parent_id=None,
                    name="http.request",status="ok",start_ns=1,duration_ns=2)
        self.assertEqual(decode(json.dumps(record).encode()),record)
        for payload in (b"[]",b"{}",b"x"*4097,b"invalid"):
            self.assertIsNone(decode(payload))
        self.assertIsNone(decode(json.dumps(dict(record,parent_id="bad")).encode()))
