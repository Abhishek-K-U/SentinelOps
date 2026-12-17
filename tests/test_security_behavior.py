import unittest
from types import SimpleNamespace
from unittest.mock import patch

from app.core.security_monitor import scan_security_processes


class SecurityBehaviorTests(unittest.TestCase):

    @patch("app.core.security_monitor.psutil.process_iter")
    def test_detection_includes_parent_process(self, mock_process_iter):
        mock_process_iter.return_value = [
            SimpleNamespace(info={
                "pid": 100,
                "name": "bash",
                "username": "user",
                "exe": "/usr/bin/bash",
                "ppid": 1
            }),
            SimpleNamespace(info={
                "pid": 200,
                "name": "nc",
                "username": "user",
                "exe": "/usr/bin/nc",
                "ppid": 100
            })
        ]

        result = scan_security_processes()

        self.assertEqual(result["scanned_processes"], 2)
        self.assertEqual(result["detection_count"], 1)

        detection = result["detections"][0]
        self.assertEqual(detection["pid"], 200)
        self.assertEqual(detection["parent_pid"], 100)
        self.assertEqual(detection["parent_name"], "bash")

    @patch("app.core.security_monitor.psutil.process_iter")
    def test_missing_parent_name_is_unknown(self, mock_process_iter):
        mock_process_iter.return_value = [
            SimpleNamespace(info={
                "pid": 200,
                "name": "nc",
                "username": "user",
                "exe": "/usr/bin/nc",
                "ppid": 999
            })
        ]

        result = scan_security_processes()
        detection = result["detections"][0]

        self.assertEqual(detection["parent_pid"], 999)
        self.assertEqual(detection["parent_name"], "Unknown")


if __name__ == "__main__":
    unittest.main()
