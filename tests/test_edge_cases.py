import unittest
from function import analyze_api_logs

class TestEdgeCases(unittest.TestCase):
    def test_empty_input(self):
        result = analyze_api_logs([])
        self.assertIn("error", result)

    def test_malformed_entry(self):
        bad_logs = [{"timestamp": "not-a-timestamp", "endpoint": "/api/test"}]
        result = analyze_api_logs(bad_logs)
        # Should return error if no valid logs remain
        self.assertIn("error", result)

    def test_single_entry(self):
        single_log = [{
            "timestamp": "2025-01-15T10:30:00Z",
            "endpoint": "/api/users",
            "method": "GET",
            "response_time_ms": 200,
            "status_code": 200,
            "user_id": "u1",
            "request_size_bytes": 100,
            "response_size_bytes": 500
        }]
        result = analyze_api_logs(single_log)
        self.assertEqual(result["summary"]["total_requests"], 1)

if __name__ == '__main__':
    unittest.main()