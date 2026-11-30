
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from main import app
import database


class CreateTaskTests(unittest.TestCase):
    def setUp(self):
        storage = patch.object(database, "tasks_db", list(database.tasks_db))
        storage.start()
        self.addCleanup(storage.stop)
        self.client = TestClient(app)

    def test_creates_tasks_in_all_quadrants_and_updates_statistics(self):
        for index, (important, urgent) in enumerate(
            ((True, True), (True, False), (False, True), (False, False)), 1
        ):
            with self.subTest(quadrant=index):
                response = self.client.post("/api/v1/tasks", json={
                    "title": f"  Новая задача {index}  ",
                    "is_important": important,
                    "is_urgent": urgent,
                })
                self.assertEqual(response.status_code, 201)
                task = response.json()
                self.assertEqual(task["id"], 4 + index)
                self.assertEqual(task["title"], f"Новая задача {index}")
                self.assertEqual(task["quadrant"], f"Q{index}")
                self.assertFalse(task["completed"])
                self.assertEqual(self.client.get(f"/api/v1/tasks/{task['id']}").json(), task)
        stats = self.client.get("/api/v1/stats").json()
        self.assertEqual(stats["total_tasks"], 8)
        self.assertEqual(sum(stats["by_quadrant"].values()), 8)
        self.assertEqual(stats["by_status"]["pending"], 7)

    def test_rejects_the_invalid_payload_from_the_assignment(self):
        response = self.client.post("/api/v1/tasks", json={
            "title": "", "is_important": "yes", "wrong_field": 123,
        })
        self.assertEqual(response.status_code, 422)
        self.assertEqual(
            {error["loc"][-1] for error in response.json()["detail"]},
            {"title", "is_important", "is_urgent", "wrong_field"},
        )
        self.assertEqual(self.client.get("/api/v1/tasks").json()["count"], 4)

    def test_rejects_whitespace_long_titles_and_extra_fields(self):
        base = {"title": "Задача", "is_important": True, "is_urgent": False}
        for change in ({"title": "   "}, {"title": "a" * 101}, {"description": "a" * 501}, {"quadrant": "Q4"}):
            with self.subTest(change=next(iter(change))):
                response = self.client.post("/api/v1/tasks", json=base | change)
                self.assertEqual(response.status_code, 422)
        self.assertEqual(self.client.get("/api/v1/tasks").json()["count"], 4)


if __name__ == "__main__":
    unittest.main()
