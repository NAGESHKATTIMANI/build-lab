"""Backup support for workbook mutations."""

from datetime import datetime
from pathlib import Path
import shutil


class BackupManager:
    def __init__(self, workbook_path: Path, retention: int = 20) -> None:
        self.workbook_path = workbook_path
        self.backup_dir = workbook_path.parent / "backups"
        self.retention = retention

    def create_backup(self) -> Path | None:
        if not self.workbook_path.exists():
            return None
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        target = self.backup_dir / f"{self.workbook_path.stem}_{stamp}.xlsx"
        shutil.copy2(self.workbook_path, target)
        backups = sorted(self.backup_dir.glob(f"{self.workbook_path.stem}_*.xlsx"))
        for old_backup in backups[:-self.retention]:
            old_backup.unlink()
        return target
