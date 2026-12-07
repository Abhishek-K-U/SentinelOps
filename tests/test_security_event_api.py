import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


class SecurityEventAPITests(unittest.TestCase):

    @patch("app.main.get_security_events")
    def test_list_security_events(self, mock_events):
        mock_events.return_value = [
            {"event_type": "SCAN_COMPLETED"}
        ]

        response = client.get("/api/security/events")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total"], 1)
        mock_events.assert_called_once_with(limit=100)

    @patch("app.main.get_security_events")
    def test_custom_event_limit(self, mock_events):
        mock_events.return_value = []

        response = client.get("/api/security/events?limit=10")

        self.assertEqual(response.status_code, 200)
        mock_events.assert_called_once_with(limit=10)

    def test_zero_event_limit_returns_422(self):
        response = client.get("/api/security/events?limit=0")
        self.assertEqual(response.status_code, 422)

    def test_event_limit_above_500_returns_422(self):
        response = client.get("/api/security/events?limit=501")
        self.assertEqual(response.status_code, 422)

    @patch("app.main.log_security_scan")
    @patch("app.main.scan_security_processes")
    def test_security_scan_records_event(
        self,
        mock_scan,
        mock_logger
    ):
        mock_scan.return_value = {
            "timestamp": "2026-12-07T10:00:00+00:00",
            "scan_status": "completed",
            "scanned_processes": 100,
            "detection_count": 0,
            "detections": []
        }

        response = client.get("/api/security/scan")

        self.assertEqual(response.status_code, 200)
        mock_logger.assert_called_once_with(mock_scan.return_value)


if __name__ == "__main__":
    unittest.main()
