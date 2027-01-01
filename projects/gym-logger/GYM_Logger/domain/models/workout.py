"""Validated workout domain entities."""

from datetime import date, datetime, timezone
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class WorkoutSession(BaseModel):
    """A workout session, which owns zero or more individual set records."""

    model_config = ConfigDict(str_strip_whitespace=True)

    session_id: UUID = Field(default_factory=uuid4)
    date: date
    muscle_group: str = Field(min_length=1, max_length=100)
    duration_min: int = Field(ge=0, le=1_440)
    notes: str | None = Field(default=None, max_length=2_000)
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class ExerciseLog(BaseModel):
    """One performed set; volume is intentionally calculated, not persisted."""

    session_id: UUID
    exercise_id: UUID
    set_number: int = Field(ge=1, le=100)
    reps: int = Field(ge=1, le=1_000)
    weight_kg: float = Field(ge=0, le=10_000)
    log_id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=utc_now)

    @field_validator("weight_kg")
    @classmethod
    def round_weight(cls, value: float) -> float:
        return round(value, 3)
