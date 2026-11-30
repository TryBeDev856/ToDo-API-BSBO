
from datetime import datetime
from zoneinfo import ZoneInfo


MOSCOW = ZoneInfo("Europe/Moscow")
QUADRANTS = {
    (True, True): "Q1", (True, False): "Q2",
    (False, True): "Q3", (False, False): "Q4",
}


def days_until(deadline: datetime | None, now: datetime) -> int | None:
    if deadline is None:
        return None
    return (deadline.astimezone(MOSCOW).date() - now.astimezone(MOSCOW).date()).days


def priority(important: bool, deadline: datetime | None, now: datetime) -> tuple[bool, str]:
    days = days_until(deadline, now)
    urgent = days is not None and days <= 3
    return urgent, QUADRANTS[important, urgent]
