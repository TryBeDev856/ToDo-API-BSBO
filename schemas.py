
from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StringConstraints, field_validator

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=100)]
Description = Annotated[str, Field(max_length=500)]


class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Title
    description: Description | None = None
    is_important: StrictBool
    is_urgent: StrictBool

    @field_validator("is_important", "is_urgent", mode="before")
    @classmethod
    def parse_boolean_text(cls, value):
        if isinstance(value, str) and value.lower() in {"true", "false"}:
            return value.lower() == "true"
        return value


class TaskUpdate(TaskCreate):
    title: Title | None = None
    is_important: StrictBool | None = None
    is_urgent: StrictBool | None = None
    completed: StrictBool | None = None

    @field_validator("title", "is_important", "is_urgent", "completed")
    @classmethod
    def reject_explicit_null(cls, value):
        if value is None:
            raise ValueError("Поле не может быть null")
        return value


class TaskResponse(TaskCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    quadrant: str
    completed: bool
    created_at: datetime
    completed_at: datetime | None = None
