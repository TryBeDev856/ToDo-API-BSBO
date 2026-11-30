
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


class TodoApiTests(unittest.TestCase):
    def test_root_returns_application_metadata(self):
        response = client.get("/")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["api_title"], app.title)
        self.assertEqual(data["api_description"], app.description)
        self.assertEqual(data["api_version"], app.version)
        self.assertEqual(data["api_author"], app.contact["name"])

    def test_lists_tasks(self):
        data = client.get("/api/v1/tasks").json()
        self.assertEqual(data["count"], 4)
        self.assertEqual([task["id"] for task in data["tasks"]], [1, 2, 3, 4])

    def test_filters_by_quadrant(self):
        for index in range(1, 5):
            with self.subTest(quadrant=index):
                data = client.get(f"/api/v1/tasks/quadrant/Q{index}").json()
                self.assertEqual(data["quadrant"], f"Q{index}")
                self.assertEqual([task["id"] for task in data["tasks"]], [index])

    def test_unknown_quadrant_returns_400(self):
        self.assertEqual(client.get("/api/v1/tasks/quadrant/Q5").status_code, 400)

    def test_statistics_match_the_current_data(self):
        response = client.get("/api/v1/stats")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            "total_tasks": 4,
            "by_quadrant": {"Q1": 1, "Q2": 1, "Q3": 1, "Q4": 1},
            "by_status": {"completed": 1, "pending": 3},
        })
        with patch("database.tasks_db", []):
            result = client.get("/api/v1/stats").json()
        self.assertEqual(result["total_tasks"], 0)
        self.assertEqual(result["by_quadrant"], dict.fromkeys(("Q1", "Q2", "Q3", "Q4"), 0))

    def test_filters_both_statuses(self):
        for status, expected in (("completed", [4]), ("pending", [1, 2, 3])):
            with self.subTest(status=status):
                data = client.get(f"/api/v1/tasks/status/{status}").json()
                self.assertEqual(data["status"], status)
                self.assertEqual(data["count"], len(expected))
                self.assertEqual([task["id"] for task in data["tasks"]], expected)

    def test_unknown_status_returns_404(self):
        self.assertEqual(client.get("/api/v1/tasks/status/unknown").status_code, 404)

    def test_searches_title_and_description_case_insensitively(self):
        for keyword, expected in (("ПРОЕКТ", [1]), ("примеры", [2]), ("  СЕРИАЛ  ", [4])):
            with self.subTest(keyword=keyword):
                response = client.get("/api/v1/tasks/search", params={"q": keyword})
                self.assertEqual(response.status_code, 200)
                self.assertEqual([task["id"] for task in response.json()["tasks"]], expected)

    def test_short_or_missing_query_returns_422(self):
        for params in ({}, {"q": "я"}, {"q": "   "}, {"q": " я "}):
            with self.subTest(params=params):
                self.assertEqual(client.get("/api/v1/tasks/search", params=params).status_code, 422)

    def test_search_without_matches_returns_404(self):
        self.assertEqual(client.get("/api/v1/tasks/search", params={"q": "аэропорт"}).status_code, 404)

    def test_gets_task_by_id(self):
        response = client.get("/api/v1/tasks/3")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["id"], 3)
        self.assertIsNone(response.json()["description"])

    def test_unknown_id_returns_404(self):
        self.assertEqual(client.get("/api/v1/tasks/99").status_code, 404)

    def test_non_integer_id_returns_422(self):
        self.assertEqual(client.get("/api/v1/tasks/missing").status_code, 422)


if __name__ == "__main__":
    unittest.main()
