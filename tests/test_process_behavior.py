import unittest
from unittest.mock import Mock, patch

from app.core.process_monitor import get_process_summary


class ProcessBehaviorTests(unittest.TestCase):

    @patch("app.core.process_monitor.time.sleep")
    @patch("app.core.process_monitor.psutil.process_iter")
    def test_parent_process_information(
        self, mock_process_iter, mock_sleep
    ):
        parent = Mock()
        parent.info = {
            "pid": 100,
            "name": "parent_app",
            "username": "user",
            "memory_percent": 2.0,
            "ppid": 1
        }
        parent.cpu_percent.return_value = 0.0

        child = Mock()
        child.info = {
            "pid": 200,
            "name": "child_app",
            "username": "user",
            "memory_percent": 1.0,
            "ppid": 100
        }
        child.cpu_percent.return_value = 0.0

        mock_process_iter.return_value = [parent, child]

        result = get_process_summary(limit=20)

        processes = {
            item["pid"]: item
            for item in result["processes"]
        }

        self.assertEqual(processes[200]["parent_pid"], 100)
        self.assertEqual(
            processes[200]["parent_name"], "parent_app"
        )

    @patch("app.core.process_monitor.time.sleep")
    @patch("app.core.process_monitor.psutil.process_iter")
    def test_unknown_parent_process(
        self, mock_process_iter, mock_sleep
    ):
        process = Mock()
        process.info = {
            "pid": 200,
            "name": "child_app",
            "username": "user",
            "memory_percent": 1.0,
            "ppid": 999
        }
        process.cpu_percent.return_value = 0.0

        mock_process_iter.return_value = [process]

        result = get_process_summary()

        self.assertEqual(
            result["processes"][0]["parent_name"], "Unknown"
        )


    @patch("app.core.process_monitor.time.sleep")
    @patch("app.core.process_monitor.psutil.process_iter")
    def test_executable_path_information(
        self, mock_process_iter, mock_sleep
    ):
        process = Mock()
        process.info = {
            "pid": 300,
            "name": "python",
            "username": "user",
            "memory_percent": 1.5,
            "ppid": 1,
            "exe": "/usr/bin/python"
        }
        process.cpu_percent.return_value = 0.0

        mock_process_iter.return_value = [process]

        result = get_process_summary()

        self.assertEqual(
            result["processes"][0]["executable_path"],
            "/usr/bin/python"
        )




if __name__ == "__main__":
    unittest.main()
