"""Simple Streamlit interface for GymLogger."""

from datetime import date
from pathlib import Path
from uuid import UUID

import pandas as pd
import streamlit as st

from config.settings import Settings
from config.default_exercises import DEFAULT_EXERCISES
from domain.models import BodyMeasurement, Exercise, ExerciseLog, WorkoutSession
from infrastructure.excel.workbook_manager import WorkbookManager
from infrastructure.repositories.excel_repositories import (
    ExcelExerciseRepository,
    ExcelMeasurementRepository,
    ExcelWorkoutRepository,
)


st.set_page_config(page_title="GymLogger", page_icon="💪", layout="wide")


@st.cache_resource
def repositories():
    settings = Settings.from_environment(Path(__file__).resolve().parent)
    manager = WorkbookManager(settings.data_path, settings.backup_retention)
    exercise_repo = ExcelExerciseRepository(manager)
    if not exercise_repo.list_all():
        for name, muscle_group, equipment in DEFAULT_EXERCISES:
            exercise_repo.add(Exercise(exercise_name=name, muscle_group=muscle_group, equipment=equipment))
    return (
        ExcelWorkoutRepository(manager, exercise_repo),
        exercise_repo,
        ExcelMeasurementRepository(manager),
    )


workouts, exercises, measurements = repositories()


def dashboard() -> None:
    st.title("💪 GymLogger")
    st.caption("Your simple personal workout and fitness tracker")
    sessions = workouts.list_sessions()
    exercise_list = exercises.list_all()
    measurement_list = measurements.list_all()
    current = measurement_list[-1] if measurement_list else None
    cols = st.columns(4)
    cols[0].metric("Workout sessions", len(sessions))
    cols[1].metric("Exercises", len(exercise_list))
    cols[2].metric("Current weight", f"{current.weight_kg:.1f} kg" if current else "—")
    cols[3].metric("Current waist", f"{current.waist_cm:.1f} cm" if current else "—")
    st.subheader("Recent workouts")
    if sessions:
        st.dataframe(pd.DataFrame([s.model_dump(mode="json") for s in sessions[-10:][::-1]]), use_container_width=True, hide_index=True)
    else:
        st.info("No workouts logged yet. Use Log workout to get started.")


def log_workout() -> None:
    st.title("Log workout")
    library = exercises.list_all()
    if not library:
        st.warning("Add at least one exercise in Exercise library first.")
        return
    with st.form("workout_form"):
        workout_date = st.date_input("Workout date", value=date.today())
        muscle_group = st.text_input("Muscle group", placeholder="Chest, Back, Legs...")
        duration = st.number_input("Duration (minutes)", min_value=0, max_value=1440, value=60)
        selected = st.multiselect("Exercises", library, format_func=lambda item: item.exercise_name)
        rows: list[dict[str, object]] = []
        for exercise in selected:
            st.markdown(f"**{exercise.exercise_name}**")
            sets = st.number_input(f"Sets for {exercise.exercise_name}", min_value=1, max_value=20, value=3, key=f"sets_{exercise.exercise_id}")
            for number in range(1, int(sets) + 1):
                left, right = st.columns(2)
                reps = left.number_input(f"Set {number} reps", min_value=1, value=10, key=f"reps_{exercise.exercise_id}_{number}")
                weight = right.number_input(f"Set {number} weight (kg)", min_value=0.0, value=0.0, step=0.5, key=f"weight_{exercise.exercise_id}_{number}")
                rows.append({"exercise": exercise, "set_number": number, "reps": reps, "weight": weight})
        notes = st.text_area("Notes (optional)")
        submitted = st.form_submit_button("Save workout", type="primary")
    if submitted:
        if not muscle_group.strip() or not selected:
            st.error("Enter a muscle group and select at least one exercise.")
            return
        session = WorkoutSession(date=workout_date, muscle_group=muscle_group, duration_min=int(duration), notes=notes or None)
        logs = [ExerciseLog(session_id=session.session_id, exercise_id=row["exercise"].exercise_id, set_number=int(row["set_number"]), reps=int(row["reps"]), weight_kg=float(row["weight"])) for row in rows]
        try:
            workouts.create_session(session, logs)
            st.success("Workout saved successfully.")
        except Exception as exc:
            st.error(f"Could not save workout: {exc}")


def body_tracking() -> None:
    st.title("Body tracking")
    with st.form("measurement_form"):
        measured_on = st.date_input("Measurement date", value=date.today())
        weight = st.number_input("Weight (kg)", min_value=0.1, step=0.1)
        waist = st.number_input("Waist (cm)", min_value=0.1, step=0.1)
        notes = st.text_area("Notes (optional)")
        submitted = st.form_submit_button("Save measurement", type="primary")
    if submitted:
        try:
            measurements.add(BodyMeasurement(date=measured_on, weight_kg=weight, waist_cm=waist, notes=notes or None))
            st.success("Measurement saved successfully.")
        except Exception as exc:
            st.error(f"Could not save measurement: {exc}")
    history = measurements.list_all()
    if history:
        st.subheader("Measurement history")
        frame = pd.DataFrame([item.model_dump(mode="json") for item in history]).sort_values("date")
        st.line_chart(frame.set_index("date")[['weight_kg', 'waist_cm']])
        st.dataframe(frame, use_container_width=True, hide_index=True)


def exercise_library() -> None:
    st.title("Exercise library")
    with st.form("exercise_form"):
        name = st.text_input("Exercise name")
        muscle = st.text_input("Primary muscle group")
        equipment = st.text_input("Equipment", placeholder="Barbell, Dumbbell, Machine...")
        description = st.text_area("Description (optional)")
        submitted = st.form_submit_button("Add exercise", type="primary")
    if submitted:
        try:
            exercises.add(Exercise(exercise_name=name, muscle_group=muscle, equipment=equipment, description=description or None))
            st.success("Exercise added.")
        except Exception as exc:
            st.error(f"Could not add exercise: {exc}")
    current = exercises.list_all()
    if current:
        st.dataframe(pd.DataFrame([item.model_dump(mode="json") for item in current]), use_container_width=True, hide_index=True)
        st.subheader("Delete an exercise")
        st.caption("Exercises with workout history cannot be deleted so your past workouts remain intact.")
        for exercise in current:
            details = f"{exercise.exercise_name} · {exercise.muscle_group} · {exercise.equipment}"
            info, action = st.columns([5, 1])
            info.write(details)
            if action.button("Delete", key=f"delete_exercise_{exercise.exercise_id}"):
                try:
                    if exercises.delete(exercise.exercise_id):
                        st.success(f"Deleted {exercise.exercise_name}.")
                        st.rerun()
                    else:
                        st.warning("Exercise was not found.")
                except Exception as exc:
                    st.error(f"Could not delete exercise: {exc}")


page = st.sidebar.radio("Navigation", ["Dashboard", "Log workout", "Body tracking", "Exercise library"])
if page == "Dashboard":
    dashboard()
elif page == "Log workout":
    log_workout()
elif page == "Body tracking":
    body_tracking()
else:
    exercise_library()
