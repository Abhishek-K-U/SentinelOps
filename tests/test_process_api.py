import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


class ProcessAPITests(unittest.TestCase):

    @patch("app.main.get_process_summary")
    def test_default_process_limit(self, mock_summary):
        mock_summary.return_value = {
            "total": 20,
            "sort_by": "memory",
            "processes": []
        }

        response = client.get("/api/system/processes")

        self.assertEqual(response.status_code, 200)
        mock_summary.assert_called_once_with(
            limit=20,
            sort_by="memory"
        )

    @patch("app.main.get_process_summary")
    def test_custom_process_limit(self, mock_summary):
        mock_summary.return_value = {
            "total": 5,
            "sort_by": "memory",
            "processes": []
        }

        response = client.get("/api/system/processes?limit=5")

        self.assertEqual(response.status_code, 200)
        mock_summary.assert_called_once_with(
            limit=5,
            sort_by="memory"
        )

    @patch("app.main.get_process_summary")
    def test_cpu_sorting(self, mock_summary):
        mock_summary.return_value = {
            "total": 20,
            "sort_by": "cpu",
            "processes": []
        }

        response = client.get(
            "/api/system/processes?sort_by=cpu"
        )

        self.assertEqual(response.status_code, 200)
        mock_summary.assert_called_once_with(
            limit=20,
            sort_by="cpu"
        )

    @patch("app.main.get_process_summary")
    def test_memory_sorting(self, mock_summary):
        mock_summary.return_value = {
            "total": 20,
            "sort_by": "memory",
            "processes": []
        }

        response = client.get(
            "/api/system/processes?sort_by=memory"
        )

        self.assertEqual(response.status_code, 200)

    def test_invalid_sorting_returns_422(self):
        response = client.get(
            "/api/system/processes?sort_by=disk"
        )
        self.assertEqual(response.status_code, 422)

    def test_minimum_process_limit(self):
        response = client.get("/api/system/processes?limit=1")
        self.assertEqual(response.status_code, 200)

    def test_maximum_process_limit(self):
        response = client.get("/api/system/processes?limit=100")
        self.assertEqual(response.status_code, 200)

    def test_zero_process_limit_returns_422(self):
        response = client.get("/api/system/processes?limit=0")
        self.assertEqual(response.status_code, 422)

    def test_limit_above_100_returns_422(self):
        response = client.get("/api/system/processes?limit=101")
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
