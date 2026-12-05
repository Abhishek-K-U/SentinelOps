import unittest

from app.core.security_monitor import normalize_process_name


class SecurityMonitorTests(unittest.TestCase):

    def test_normalize_lowercase(self):
        self.assertEqual(normalize_process_name("MIMIKATZ"), "mimikatz")

    def test_normalize_executable_extension(self):
        self.assertEqual(normalize_process_name("Mimikatz.exe"), "mimikatz")

    def test_normalize_whitespace(self):
        self.assertEqual(normalize_process_name("  NC  "), "nc")

    def test_empty_process_name(self):
        self.assertEqual(normalize_process_name(""), "")

    def test_none_process_name(self):
        self.assertEqual(normalize_process_name(None), "")


if __name__ == "__main__":
    unittest.main()
