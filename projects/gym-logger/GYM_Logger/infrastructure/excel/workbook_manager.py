"""Safe creation, reading, and atomic writing of the Excel storage file."""

from collections.abc import Callable
from pathlib import Path
import os
import tempfile

from openpyxl import Workbook, load_workbook
from openpyxl.workbook.workbook import Workbook as OpenpyxlWorkbook

from config.constants import WORKBOOK_SHEETS
from infrastructure.excel.backup_manager import BackupManager


class WorkbookManager:
    """Owns workbook lifecycle; repositories do not access files directly."""

    def __init__(self, path: Path, backup_retention: int = 20) -> None:
        self.path = path
        self.backups = BackupManager(path, backup_retention)

    def initialize(self) -> None:
        if self.path.exists():
            self._validate_schema(self._load())
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        workbook = Workbook()
        workbook.remove(workbook.active)
        for sheet_name, columns in WORKBOOK_SHEETS.items():
            worksheet = workbook.create_sheet(sheet_name)
            worksheet.append(columns)
            worksheet.freeze_panes = "A2"
        self._atomic_save(workbook)

    def read(self, reader: Callable[[OpenpyxlWorkbook], object]) -> object:
        self.initialize()
        return reader(self._load())

    def write(self, mutator: Callable[[OpenpyxlWorkbook], object]) -> object:
        self.initialize()
        self.backups.create_backup()
        workbook = self._load()
        result = mutator(workbook)
        self._atomic_save(workbook)
        return result

    def _load(self) -> OpenpyxlWorkbook:
        return load_workbook(self.path)

    def _validate_schema(self, workbook: OpenpyxlWorkbook) -> None:
        for sheet_name, columns in WORKBOOK_SHEETS.items():
            if sheet_name not in workbook.sheetnames:
                raise ValueError(f"Workbook is missing required sheet: {sheet_name}")
            headers = [cell.value for cell in workbook[sheet_name][1]]
            if headers != columns:
                raise ValueError(f"Workbook schema mismatch in sheet: {sheet_name}")

    def _atomic_save(self, workbook: OpenpyxlWorkbook) -> None:
        descriptor, temp_name = tempfile.mkstemp(
            suffix=".xlsx", prefix="gymlogger_", dir=self.path.parent
        )
        os.close(descriptor)
        temp_path = Path(temp_name)
        try:
            workbook.save(temp_path)
            os.replace(temp_path, self.path)
        finally:
            if temp_path.exists():
                temp_path.unlink()
