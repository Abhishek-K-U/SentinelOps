import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app
from app.services import alert_manager


class AlertAPITests(unittest.TestCase):

    def setUp(self):
        alert_manager._alerts.clear()
        self.client = TestClient(app)

    def test_health_check(self):
        response = self.client.get("/api/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "healthy")

    def test_list_empty_alerts(self):
        response = self.client.get("/api/alerts")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total"], 0)

    def test_create_and_list_alert(self):
        alert_manager.create_alert({
            "pid": 12345,
            "process_name": "test-process",
            "detection_type": "watchlist_process",
            "severity": "HIGH",
            "reason": "Automated test"
        })

        response = self.client.get("/api/alerts")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total"], 1)
        self.assertEqual(
            response.json()["alerts"][0]["status"],
            "NEW"
        )

    def test_update_alert_status(self):
        alert = alert_manager.create_alert({
            "pid": 12345,
            "process_name": "test-process",
            "detection_type": "watchlist_process",
            "severity": "HIGH",
            "reason": "Automated test"
        })

        response = self.client.patch(
            f"/api/alerts/{alert['alert_id']}/status",
            json={"status": "INVESTIGATING"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["alert"]["status"],
            "INVESTIGATING"
        )

    def test_unknown_alert_returns_404(self):
        response = self.client.patch(
            "/api/alerts/UNKNOWN123/status",
            json={"status": "RESOLVED"}
        )

        self.assertEqual(response.status_code, 404)

    def test_invalid_status_returns_422(self):
        response = self.client.patch(
            "/api/alerts/UNKNOWN123/status",
            json={"status": "INVALID"}
        )

        self.assertEqual(response.status_code, 422)

    def test_security_scan_creates_alert(self):
        fake_result = {
            "timestamp": "2026-12-05T00:00:00+00:00",
            "scan_status": "completed",
            "scanned_processes": 10,
            "detection_count": 1,
            "detections": [{
                "pid": 54321,
                "process_name": "test-tool",
                "username": "tester",
                "severity": "HIGH",
                "detection_type": "watchlist_process",
                "reason": "Automated test detection",
                "status": "REVIEW_REQUIRED"
            }]
        }

        with patch(
            "app.main.scan_security_processes",
            return_value=fake_result
        ):
            response = self.client.get("/api/security/scan")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["detection_count"], 1)
        self.assertEqual(len(alert_manager.get_alerts()), 1)


if __name__ == "__main__":
    unittest.main()
