"""Body-measurement domain entity."""

from datetime import date, datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field

from domain.models.workout import utc_now


class BodyMeasurement(BaseModel):
    """Initial measurement set, designed for additive fields later."""

    model_config = ConfigDict(str_strip_whitespace=True)

    date: date
    weight_kg: float = Field(gt=0, le=1_000)
    waist_cm: float = Field(gt=0, le=1_000)
    notes: str | None = Field(default=None, max_length=2_000)
    measurement_id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
