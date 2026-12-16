import unittest
from lab.breaker_experiment import run

class BreakerExperimentTests(unittest.TestCase):
    def test_outage_and_recovery(self):
        result = run()
        retry, breaker = result["retry"], result["breaker"]
        self.assertEqual(retry["attempts"], 18)
        self.assertEqual(retry["first_recovery"], 6)
        self.assertEqual(breaker["first_recovery"], 6)
        self.assertEqual(breaker["successes"], 6)
        self.assertLess(breaker["attempts"], retry["attempts"])
        self.assertGreater(breaker["rejected"], 0)
