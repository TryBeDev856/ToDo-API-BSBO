
import unittest
from datetime import datetime, timezone

from deadlines import days_until, priority
from pydantic import ValidationError
from schemas import TaskCreate, TaskUpdate


class DeadlineTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 1, 21, 30, tzinfo=timezone.utc)

    def test_calendar_boundary_in_moscow(self):
        same_day = datetime(2026, 12, 2, 20, tzinfo=timezone.utc)
        self.assertEqual(days_until(same_day, self.now), 0)

    def test_urgency_threshold(self):
        for day, expected in ((1, (True, "Q1")), (5, (True, "Q1")), (6, (False, "Q2"))):
            with self.subTest(day=day):
                due = datetime(2026, 12, day, 20, tzinfo=timezone.utc)
                self.assertEqual(priority(True, due, self.now), expected)
        self.assertEqual(priority(False, None, self.now), (False, "Q4"))

    def test_date_input_and_nullable_deadline_update(self):
        task = TaskCreate(title="Тест дедлайна", is_important=True, deadline_at="2026-12-05")
        self.assertEqual(days_until(task.deadline_at, self.now), 3)
        self.assertEqual(TaskUpdate(deadline_at=None).model_dump(exclude_unset=True), {"deadline_at": None})
        self.assertEqual(TaskUpdate().model_dump(exclude_unset=True), {})

    def test_invalid_input(self):
        with self.assertRaises(ValidationError):
            TaskCreate(title="Тест дедлайна", is_important=True, deadline_at="2026-12-05T18:00")
        with self.assertRaises(ValidationError):
            TaskUpdate(title=None)
