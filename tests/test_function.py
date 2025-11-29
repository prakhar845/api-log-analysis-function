import unittest
import json
import os
from function import analyze_api_logs

class TestCoreFunctionality(unittest.TestCase):
    def setUp(self):
        # Load sample data from the correct path
        base_path = os.path.dirname(__file__)
        file_path = os.path.join(base_path, 'test_data', 'sample_small.json')
        with open(file_path, 'r') as f:
            self.data = json.load(f)

    def test_basic_stats_accuracy(self):
        result = analyze_api_logs(self.data)
        self.assertIn("summary", result)
        self.assertEqual(result["summary"]["total_requests"], 15)
        self.assertAlmostEqual(result["summary"]["avg_response_time_ms"], 787.2, places=1)

    def test_cost_calculation(self):
        result = analyze_api_logs(self.data)
        self.assertIn("cost_analysis", result)
        self.assertGreater(result["cost_analysis"]["total_cost_usd"], 0)

if __name__ == '__main__':
    unittest.main()