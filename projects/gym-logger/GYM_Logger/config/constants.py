"""Application-wide constants that do not vary by environment."""

WORKBOOK_SHEETS = {
    "workout_sessions": [
        "session_id", "date", "muscle_group", "duration_min", "notes",
        "created_at", "updated_at",
    ],
    "exercise_logs": [
        "log_id", "session_id", "exercise_id", "set_number", "reps",
        "weight_kg", "created_at",
    ],
    "body_measurements": [
        "measurement_id", "date", "weight_kg", "waist_cm", "notes",
        "created_at", "updated_at",
    ],
    "exercise_library": [
        "exercise_id", "exercise_name", "muscle_group", "equipment",
        "description", "created_at",
    ],
}
