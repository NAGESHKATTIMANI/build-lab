"""Exercise library domain entity."""

from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field

from domain.models.workout import utc_now


class Exercise(BaseModel):
    """A reusable exercise definition selected while recording sessions."""

    model_config = ConfigDict(str_strip_whitespace=True)

    exercise_name: str = Field(min_length=1, max_length=150)
    muscle_group: str = Field(min_length=1, max_length=100)
    equipment: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=2_000)
    exercise_id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=utc_now)
