"""Environment-driven application settings."""

from dataclasses import dataclass
from pathlib import Path
import os


@dataclass(frozen=True)
class Settings:
    """Runtime configuration for local storage."""

    data_path: Path
    backup_retention: int = 20

    @classmethod
    def from_environment(cls, project_root: Path | None = None) -> "Settings":
        root = project_root or Path(__file__).resolve().parents[1]
        raw_path = os.getenv("GYMLOGGER_DATA_PATH", "data/gym_data.xlsx")
        data_path = Path(raw_path)
        if not data_path.is_absolute():
            data_path = root / data_path
        retention = int(os.getenv("GYMLOGGER_BACKUP_RETENTION", "20"))
        return cls(data_path=data_path, backup_retention=max(1, retention))
