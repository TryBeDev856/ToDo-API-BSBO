
from datetime import date, datetime, time
from typing import Annotated, Any

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StrictBool, StringConstraints, field_validator

from deadlines import MOSCOW


Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=100)]
Description = Annotated[str, Field(max_length=500)]


class DeadlineInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    deadline_at: AwareDatetime | None = None

    @field_validator("deadline_at", mode="before")
    @classmethod
    def parse_date(cls, value: Any) -> Any:
        if isinstance(value, str) and len(value) == 10:
            day = date.fromisoformat(value)
            return datetime.combine(day, time.max, tzinfo=MOSCOW)
        if value is not None and not isinstance(value, (str, datetime)):
            raise ValueError("Укажите дату или дату и время с часовым поясом")
        return value


class TaskCreate(DeadlineInput):
    title: Title
    description: Description | None = None
    is_important: StrictBool


class TaskUpdate(DeadlineInput):
    title: Title | None = None
    description: Description | None = None
    is_important: StrictBool | None = None
    completed: StrictBool | None = None

    @field_validator("title", "is_important", "completed")
    @classmethod
    def reject_explicit_null(cls, value: Any) -> Any:
        if value is None:
            raise ValueError("Поле не может быть null")
        return value


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    is_important: bool
    is_urgent: bool
    quadrant: str
    completed: bool
    created_at: datetime
    completed_at: datetime | None
    deadline_at: datetime | None
    days_until_deadline: int | None
    status_message: str
    user_id: int | None


class DeadlineRow(BaseModel):
    title: str
    description: str | None
    created_at: datetime
    deadline_at: datetime
    days_until_deadline: int
