import unittest
from unittest.mock import patch

from agent.process_monitor import detect_alerts


class TestProcessMonitor(unittest.TestCase):

    def test_no_alerts_for_normal_process(self):
        processes = [
            {
                "pid": 101,
                "name": "python",
                "memory_percent": 5.0,
                "cpu_percent": 10.0,
            }
        ]

        alerts = detect_alerts(processes)

        self.assertEqual(len(alerts), 0)

    def test_high_memory_alert(self):
        processes = [
            {
                "pid": 102,
                "name": "browser",
                "memory_percent": 25.0,
                "cpu_percent": 10.0,
            }
        ]

        alerts = detect_alerts(processes)

        self.assertEqual(len(alerts), 1)
        self.assertEqual(
            alerts[0]["type"],
            "HIGH_PROCESS_MEMORY",
        )

    def test_high_cpu_alert(self):
        processes = [
            {
                "pid": 103,
                "name": "python",
                "memory_percent": 5.0,
                "cpu_percent": 90.0,
            }
        ]

        alerts = detect_alerts(processes)

        self.assertEqual(len(alerts), 1)
        self.assertEqual(
            alerts[0]["type"],
            "HIGH_PROCESS_CPU",
        )

    def test_multiple_alerts(self):
        processes = [
            {
                "pid": 104,
                "name": "test-process",
                "memory_percent": 25.0,
                "cpu_percent": 90.0,
            }
        ]

        alerts = detect_alerts(processes)

        self.assertEqual(len(alerts), 2)

    def test_empty_process_list(self):
        alerts = detect_alerts([])

        self.assertEqual(alerts, [])


if __name__ == "__main__":
    unittest.main()
