
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

import database
from main import app


class CrudTests(unittest.TestCase):
    def setUp(self):
        storage = patch.object(database, "tasks_db", list(database.tasks_db))
        storage.start()
        self.addCleanup(storage.stop)
        self.client = TestClient(app)

    def test_partial_update_and_completion_date(self):
        path = "/api/v1/tasks/2"
        initial = self.client.get(path).json()
        changed = self.client.put(path, json={"is_urgent": True}).json()
        self.assertEqual(changed["quadrant"], "Q1")
        self.assertEqual(changed["title"], initial["title"])
        self.assertEqual(self.client.put(path, json={"title": None}).status_code, 422)
        cleared = self.client.put(path, json={"description": None}).json()
        self.assertIsNone(cleared["description"])
        done = self.client.patch(path + "/complete").json()
        self.assertTrue(done["completed"])
        self.assertIsNotNone(done["completed_at"])
        self.assertEqual(self.client.patch(path + "/complete").json(), done)
        self.assertIsNone(self.client.put(path, json={"completed": False}).json()["completed_at"])

    def test_delete_is_empty_and_updates_statistics(self):
        path = "/api/v1/tasks/2"
        response = self.client.delete(path)
        self.assertEqual((response.status_code, response.content), (204, b""))
        self.assertEqual(self.client.get("/api/v1/stats").json()["total_tasks"], 3)
        for response in (
            self.client.get(path), self.client.put(path, json={"title": "Новая задача"}),
            self.client.patch(path + "/complete"), self.client.delete(path),
        ):
            self.assertEqual(response.status_code, 404)
