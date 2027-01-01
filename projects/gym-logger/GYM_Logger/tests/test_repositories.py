from datetime import date

import pytest

from domain.models import Exercise, ExerciseLog, WorkoutSession
from infrastructure.excel.workbook_manager import WorkbookManager
from infrastructure.repositories.excel_repositories import ExcelExerciseRepository, ExcelWorkoutRepository


def test_exercises_prevent_case_insensitive_duplicate_names(tmp_path):
    repository = ExcelExerciseRepository(WorkbookManager(tmp_path / "gym_data.xlsx"))
    repository.add(Exercise(exercise_name="Bench Press", muscle_group="Chest", equipment="Barbell"))

    with pytest.raises(ValueError, match="already exists"):
        repository.add(Exercise(exercise_name="bench press", muscle_group="Chest", equipment="Barbell"))


def test_workout_storage_checks_exercise_reference(tmp_path):
    manager = WorkbookManager(tmp_path / "gym_data.xlsx")
    exercises = ExcelExerciseRepository(manager)
    workout_repository = ExcelWorkoutRepository(manager, exercises)
    exercise = Exercise(exercise_name="Bench Press", muscle_group="Chest", equipment="Barbell")
    exercises.add(exercise)
    session = WorkoutSession(date=date(2025, 1, 1), muscle_group="Chest", duration_min=60)
    log = ExerciseLog(session_id=session.session_id, exercise_id=exercise.exercise_id, set_number=1, reps=10, weight_kg=50)

    workout_repository.create_session(session, [log])

    assert workout_repository.get_session(session.session_id) == session


def test_exercise_can_be_deleted_when_it_has_no_workout_history(tmp_path):
    repository = ExcelExerciseRepository(WorkbookManager(tmp_path / "gym_data.xlsx"))
    exercise = Exercise(exercise_name="Bench Press", muscle_group="Chest", equipment="Barbell")
    repository.add(exercise)

    assert repository.delete(exercise.exercise_id) is True
    assert repository.get(exercise.exercise_id) is None
    assert repository.delete(exercise.exercise_id) is False


def test_exercise_with_workout_history_cannot_be_deleted(tmp_path):
    manager = WorkbookManager(tmp_path / "gym_data.xlsx")
    exercises = ExcelExerciseRepository(manager)
    workout_repository = ExcelWorkoutRepository(manager, exercises)
    exercise = Exercise(exercise_name="Bench Press", muscle_group="Chest", equipment="Barbell")
    exercises.add(exercise)
    session = WorkoutSession(date=date(2025, 1, 1), muscle_group="Chest", duration_min=60)
    workout_repository.create_session(
        session,
        [ExerciseLog(session_id=session.session_id, exercise_id=exercise.exercise_id, set_number=1, reps=10, weight_kg=50)],
    )

    with pytest.raises(ValueError, match="workout history"):
        exercises.delete(exercise.exercise_id)

    assert exercises.get(exercise.exercise_id) == exercise
