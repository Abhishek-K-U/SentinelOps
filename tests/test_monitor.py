import unittest

from agent.monitor import check_warnings


class TestSentinelOpsMonitor(unittest.TestCase):

    def test_normal_usage(self):
        metrics = {
            "cpu_percent": 20,
            "memory_percent": 40,
            "disk_percent": 50,
        }

        self.assertEqual(check_warnings(metrics), [])

    def test_high_cpu_usage(self):
        metrics = {
            "cpu_percent": 90,
            "memory_percent": 40,
            "disk_percent": 50,
        }

        self.assertIn(
            "HIGH CPU USAGE",
            check_warnings(metrics)
        )

    def test_high_memory_usage(self):
        metrics = {
            "cpu_percent": 20,
            "memory_percent": 90,
            "disk_percent": 50,
        }

        self.assertIn(
            "HIGH MEMORY USAGE",
            check_warnings(metrics)
        )

    def test_high_disk_usage(self):
        metrics = {
            "cpu_percent": 20,
            "memory_percent": 40,
            "disk_percent": 90,
        }

        self.assertIn(
            "HIGH DISK USAGE",
            check_warnings(metrics)
        )


if __name__ == "__main__":
    unittest.main()
