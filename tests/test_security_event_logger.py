import json
import tempfile
import unittest
from pathlib import Path

from app.services.security_event_logger import (
    get_security_events,
    log_security_scan
)


class SecurityEventLoggerTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.log_file = Path(self.temp_dir.name) / "events.jsonl"

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_log_completed_scan(self):
        result = {
            "timestamp": "2026-12-07T10:00:00+00:00",
            "scan_status": "completed",
            "scanned_processes": 100,
            "detection_count": 0,
            "detections": []
        }

        count = log_security_scan(result, self.log_file)

        self.assertEqual(count, 1)
        events = get_security_events(log_file=self.log_file)

        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["event_type"], "SCAN_COMPLETED")

    def test_log_security_detection(self):
        result = {
            "timestamp": "2026-12-07T10:00:00+00:00",
            "scan_status": "completed",
            "scanned_processes": 100,
            "detection_count": 1,
            "detections": [{
                "pid": 1234,
                "process_name": "nc",
                "username": "user",
                "parent_pid": 100,
                "parent_name": "bash",
                "severity": "MEDIUM",
                "detection_type": "watchlist_process",
                "reason": "Netcat utility may be used for network connections",
                "status": "REVIEW_REQUIRED"
            }]
        }

        count = log_security_scan(result, self.log_file)

        self.assertEqual(count, 2)
        events = get_security_events(log_file=self.log_file)

        self.assertEqual(len(events), 2)
        self.assertEqual(events[0]["event_type"], "SECURITY_DETECTION")
        self.assertEqual(events[0]["process_name"], "nc")
        self.assertEqual(events[0]["parent_pid"], 100)
        self.assertEqual(events[0]["parent_name"], "bash")
        self.assertEqual(events[0]["severity"], "MEDIUM")

    def test_missing_log_file_returns_empty_list(self):
        events = get_security_events(log_file=self.log_file)
        self.assertEqual(events, [])

    def test_event_limit(self):
        for number in range(3):
            log_security_scan({
                "timestamp": f"2026-12-07T10:00:0{number}+00:00",
                "scan_status": "completed",
                "scanned_processes": 50,
                "detection_count": 0,
                "detections": []
            }, self.log_file)

        events = get_security_events(
            limit=2,
            log_file=self.log_file
        )

        self.assertEqual(len(events), 2)


if __name__ == "__main__":
    unittest.main()
