"""Storage ports. Application code depends on these, never on Excel."""

from abc import ABC, abstractmethod
from uuid import UUID

from domain.models import BodyMeasurement, Exercise, ExerciseLog, WorkoutSession


class WorkoutRepository(ABC):
    @abstractmethod
    def create_session(self, session: WorkoutSession, logs: list[ExerciseLog]) -> None: ...

    @abstractmethod
    def get_session(self, session_id: UUID) -> WorkoutSession | None: ...

    @abstractmethod
    def list_sessions(self) -> list[WorkoutSession]: ...

    @abstractmethod
    def delete_session(self, session_id: UUID) -> bool: ...


class ExerciseRepository(ABC):
    @abstractmethod
    def add(self, exercise: Exercise) -> None: ...

    @abstractmethod
    def get(self, exercise_id: UUID) -> Exercise | None: ...

    @abstractmethod
    def delete(self, exercise_id: UUID) -> bool: ...

    @abstractmethod
    def list_all(self) -> list[Exercise]: ...


class MeasurementRepository(ABC):
    @abstractmethod
    def add(self, measurement: BodyMeasurement) -> None: ...

    @abstractmethod
    def list_all(self) -> list[BodyMeasurement]: ...
