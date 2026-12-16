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
        self.assertEqual(breaker["attempts"], 9)
        self.assertEqual(breaker["rejected"], 5)
        self.assertEqual(retry["rejected"], 0)
        self.assertEqual(retry["successes"], 6)
