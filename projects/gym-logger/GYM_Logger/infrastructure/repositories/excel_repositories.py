"""Excel implementations of the storage ports."""

from collections.abc import Iterable
from datetime import date, datetime
from typing import Any
from uuid import UUID

from domain.models import BodyMeasurement, Exercise, ExerciseLog, WorkoutSession
from infrastructure.excel.workbook_manager import WorkbookManager
from infrastructure.repositories.base import ExerciseRepository, MeasurementRepository, WorkoutRepository


def _serialize(model: Any, columns: list[str]) -> list[Any]:
    values = model.model_dump()
    serialized: list[Any] = []
    for column in columns:
        value = values[column]
        if isinstance(value, (UUID, date, datetime)):
            serialized.append(str(value) if isinstance(value, UUID) else value.isoformat())
        else:
            serialized.append(value)
    return serialized


def _rows(worksheet: Any) -> Iterable[dict[str, Any]]:
    headers = [cell.value for cell in worksheet[1]]
    for row in worksheet.iter_rows(min_row=2, values_only=True):
        if any(value is not None for value in row):
            yield dict(zip(headers, row, strict=True))


class ExcelExerciseRepository(ExerciseRepository):
    def __init__(self, manager: WorkbookManager) -> None:
        self.manager = manager

    def add(self, exercise: Exercise) -> None:
        def append(workbook: Any) -> None:
            sheet = workbook["exercise_library"]
            name = exercise.exercise_name.casefold()
            if any(str(row["exercise_name"]).casefold() == name for row in _rows(sheet)):
                raise ValueError(f"Exercise already exists: {exercise.exercise_name}")
            sheet.append(_serialize(exercise, [cell.value for cell in sheet[1]]))
        self.manager.write(append)

    def get(self, exercise_id: UUID) -> Exercise | None:
        return next((Exercise.model_validate(row) for row in self.manager.read(
            lambda wb: list(_rows(wb["exercise_library"]))) if row["exercise_id"] == str(exercise_id)), None)

    def delete(self, exercise_id: UUID) -> bool:
        def remove(workbook: Any) -> bool:
            exercise_id_value = str(exercise_id)
            logs_sheet = workbook["exercise_logs"]
            if any(row["exercise_id"] == exercise_id_value for row in _rows(logs_sheet)):
                raise ValueError("Cannot delete an exercise that has workout history")

            sheet = workbook["exercise_library"]
            for row_number in range(sheet.max_row, 1, -1):
                if sheet.cell(row=row_number, column=1).value == exercise_id_value:
                    sheet.delete_rows(row_number)
                    return True
            return False

        return self.manager.write(remove)

    def list_all(self) -> list[Exercise]:
        return [Exercise.model_validate(row) for row in self.manager.read(
            lambda wb: list(_rows(wb["exercise_library"]))) ]


class ExcelMeasurementRepository(MeasurementRepository):
    def __init__(self, manager: WorkbookManager) -> None:
        self.manager = manager

    def add(self, measurement: BodyMeasurement) -> None:
        def append(workbook: Any) -> None:
            sheet = workbook["body_measurements"]
            if any(row["measurement_id"] == str(measurement.measurement_id) for row in _rows(sheet)):
                raise ValueError("Measurement ID already exists")
            sheet.append(_serialize(measurement, [cell.value for cell in sheet[1]]))
        self.manager.write(append)

    def list_all(self) -> list[BodyMeasurement]:
        return [BodyMeasurement.model_validate(row) for row in self.manager.read(
            lambda wb: list(_rows(wb["body_measurements"]))) ]


class ExcelWorkoutRepository(WorkoutRepository):
    def __init__(self, manager: WorkbookManager, exercises: ExerciseRepository) -> None:
        self.manager = manager
        self.exercises = exercises

    def create_session(self, session: WorkoutSession, logs: list[ExerciseLog]) -> None:
        if any(log.session_id != session.session_id for log in logs):
            raise ValueError("Every exercise log must belong to the workout session")
        if len({log.set_number for log in logs}) != len(logs):
            # Set number may repeat across exercises; validate composite key instead.
            duplicate_keys = {(log.exercise_id, log.set_number) for log in logs}
            if len(duplicate_keys) != len(logs):
                raise ValueError("An exercise cannot have duplicate set numbers in one session")
        unknown = [log.exercise_id for log in logs if self.exercises.get(log.exercise_id) is None]
        if unknown:
            raise ValueError("Exercise log references an unknown exercise")

        def append(workbook: Any) -> None:
            sessions = workbook["workout_sessions"]
            if any(row["session_id"] == str(session.session_id) for row in _rows(sessions)):
                raise ValueError("Workout session ID already exists")
            sessions.append(_serialize(session, [cell.value for cell in sessions[1]]))
            logs_sheet = workbook["exercise_logs"]
            columns = [cell.value for cell in logs_sheet[1]]
            for log in logs:
                logs_sheet.append(_serialize(log, columns))
        self.manager.write(append)

    def get_session(self, session_id: UUID) -> WorkoutSession | None:
        records = self.manager.read(lambda wb: list(_rows(wb["workout_sessions"])))
        return next((WorkoutSession.model_validate(row) for row in records if row["session_id"] == str(session_id)), None)

    def list_sessions(self) -> list[WorkoutSession]:
        return [WorkoutSession.model_validate(row) for row in self.manager.read(
            lambda wb: list(_rows(wb["workout_sessions"]))) ]

    def delete_session(self, session_id: UUID) -> bool:
        raise NotImplementedError("Deletion is introduced in Milestone 2")
