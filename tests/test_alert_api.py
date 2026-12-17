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
            "reason": "Automated test",
            "executable_path": "/tmp/test-process",
            "parent_pid": 100,
            "parent_name": "bash"
        })

        response = self.client.get("/api/alerts")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total"], 1)

        alert = response.json()["alerts"][0]

        self.assertEqual(alert["status"], "NEW")
        self.assertEqual(alert["executable_path"], "/tmp/test-process")
        self.assertEqual(alert["parent_pid"], 100)
        self.assertEqual(alert["parent_name"], "bash")

    def test_alert_without_parent_context(self):
        alert = alert_manager.create_alert({
            "pid": 12345,
            "process_name": "test-process",
            "detection_type": "watchlist_process"
        })

        self.assertIsNone(alert["executable_path"])
        self.assertIsNone(alert["parent_pid"])
        self.assertEqual(alert["parent_name"], "Unknown")

    def test_duplicate_active_alert_is_reused(self):
        detection = {
            "pid": 12345,
            "process_name": "test-process",
            "detection_type": "watchlist_process",
            "severity": "HIGH",
            "parent_pid": 100,
            "parent_name": "bash"
        }

        first_alert = alert_manager.create_alert(detection)
        second_alert = alert_manager.create_alert(detection)

        self.assertEqual(first_alert["alert_id"], second_alert["alert_id"])
        self.assertEqual(len(alert_manager.get_alerts()), 1)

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
                "executable_path": "/tmp/test-tool",
                "parent_pid": 100,
                "parent_name": "bash",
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

        alerts = alert_manager.get_alerts()
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["parent_pid"], 100)
        self.assertEqual(alerts[0]["parent_name"], "bash")
        self.assertEqual(alerts[0]["executable_path"], "/tmp/test-tool")


if __name__ == "__main__":
    unittest.main()
