
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StringConstraints


class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    description: Annotated[str, Field(max_length=1000)] | None = None
    is_important: StrictBool
    is_urgent: StrictBool
