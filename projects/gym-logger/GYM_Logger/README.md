# GymLogger

A local, single-user workout and fitness tracker. Streamlit is the presentation layer; domain models and use cases are independent of the Excel implementation, allowing a future database migration.

## Milestone 1: Foundation

Implemented: validated Pydantic domain entities, Excel workbook schema and initialization, atomic file replacement, pre-write backups, repository interfaces, initial Excel repositories, duplicate exercise-name checks, and workout-to-exercise referential-integrity checks.

The workbook is created automatically on first use at `data/gym_data.xlsx` (or `GYMLOGGER_DATA_PATH`). It is ignored by Git, as are backups and `.env` files.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest
```

## Current scope

Advanced use-case workflows and analytics remain future work. The current simple Streamlit UI includes a dashboard, workout logging, body tracking, and exercise-library management, including deletion of exercises without workout history.

## Run the simple UI

```powershell
\.venv\Scripts\Activate.ps1
streamlit run app.py
```

The workbook is created automatically at `data/gym_data.xlsx` when the app first runs.
