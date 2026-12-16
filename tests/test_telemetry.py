import unittest
from distributed.telemetry import Metrics

class TelemetryTests(unittest.TestCase):
    def test_cardinality_and_counts(self):
        m=Metrics()
        for i in range(100):
            m.record('GET','/unknown/'+str(i),404,.01)
        m.record('POST','/orders',200,.1)
        self.assertEqual(len(m.counts),2)
        self.assertEqual(m.counts[('GET','other','4xx')],100)
        self.assertIn('portfolio_http_requests_total{method="GET",route="other",status="4xx"} 100',m.render())
        self.assertNotIn('/unknown/',m.render())
