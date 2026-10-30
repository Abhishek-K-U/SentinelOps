import unittest
from unittest.mock import patch

from agent.report import generate_alerts, generate_report


class TestReport(unittest.TestCase):

    def test_no_alerts(self):
        metrics = {
            "cpu_percent": 20,
            "ram_percent": 30,
            "disk_percent": 40
        }

        alerts = generate_alerts(metrics)
        self.assertEqual(len(alerts), 0)

    def test_cpu_alert(self):
        metrics = {
            "cpu_percent": 90,
            "ram_percent": 30,
            "disk_percent": 40
        }

        alerts = generate_alerts(metrics)
        self.assertEqual(alerts[0]["type"], "CPU_HIGH")

    def test_all_alerts(self):
        metrics = {
            "cpu_percent": 95,
            "ram_percent": 90,
            "disk_percent": 95
        }

        alerts = generate_alerts(metrics)
        self.assertEqual(len(alerts), 3)

    @patch("agent.report.collect_metrics")
    def test_report_structure(self, mock_metrics):
        mock_metrics.return_value = {
            "cpu_percent": 20,
            "ram_percent": 30,
            "disk_percent": 40,
            "uptime_seconds": 1000
        }

        report = generate_report()

        self.assertEqual(report["project"], "SentinelOps")
        self.assertIn("metrics", report)
        self.assertIn("alerts", report)
        self.assertEqual(report["status"], "HEALTHY")


if __name__ == "__main__":
    unittest.main()
