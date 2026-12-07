import unittest

from app.core.security_monitor import (
    is_suspicious_executable_path
)


class SecurityPathTests(unittest.TestCase):

    def test_linux_tmp_directory(self):
        self.assertTrue(
            is_suspicious_executable_path(
                "/tmp/test-tool",
                "Linux"
            )
        )

    def test_linux_var_tmp_directory(self):
        self.assertTrue(
            is_suspicious_executable_path(
                "/var/tmp/test-tool",
                "Linux"
            )
        )

    def test_linux_dev_shm_directory(self):
        self.assertTrue(
            is_suspicious_executable_path(
                "/dev/shm/test-tool",
                "Linux"
            )
        )

    def test_normal_linux_directory(self):
        self.assertFalse(
            is_suspicious_executable_path(
                "/usr/bin/python3",
                "Linux"
            )
        )

    def test_windows_temp_directory(self):
        self.assertTrue(
            is_suspicious_executable_path(
                r"C:\Users\Test\AppData\Local\Temp\tool.exe",
                "Windows"
            )
        )

    def test_windows_system_directory(self):
        self.assertFalse(
            is_suspicious_executable_path(
                r"C:\Windows\System32\notepad.exe",
                "Windows"
            )
        )

    def test_empty_path(self):
        self.assertFalse(
            is_suspicious_executable_path("", "Linux")
        )

    def test_none_path(self):
        self.assertFalse(
            is_suspicious_executable_path(None, "Linux")
        )


if __name__ == "__main__":
    unittest.main()
