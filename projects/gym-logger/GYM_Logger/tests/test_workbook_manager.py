from openpyxl import load_workbook

from config.constants import WORKBOOK_SHEETS
from infrastructure.excel.workbook_manager import WorkbookManager


def test_initialization_creates_expected_workbook(tmp_path):
    path = tmp_path / "gym_data.xlsx"
    manager = WorkbookManager(path)

    manager.initialize()

    workbook = load_workbook(path)
    assert workbook.sheetnames == list(WORKBOOK_SHEETS)
    assert [cell.value for cell in workbook["exercise_logs"][1]] == WORKBOOK_SHEETS["exercise_logs"]


def test_write_creates_backup_and_persists_change(tmp_path):
    path = tmp_path / "gym_data.xlsx"
    manager = WorkbookManager(path)
    manager.initialize()

    manager.write(lambda workbook: workbook["exercise_library"].append(["id", "Name", "Chest", "Barbell", None, "2025-01-01T00:00:00Z"]))

    assert len(list((tmp_path / "backups").glob("gym_data_*.xlsx"))) == 1
    assert load_workbook(path)["exercise_library"].max_row == 2
