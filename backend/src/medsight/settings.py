from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _positive_int(name: str, default: int) -> int:
    raw = os.getenv(name, str(default))
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer") from exc
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero")
    return value


@dataclass(frozen=True, slots=True)
class Settings:
    storage_dir: Path
    max_upload_mb: int
    max_voxels: int
    allowed_origins: tuple[str, ...]
    log_level: str

    @classmethod
    def from_env(cls) -> "Settings":
        try:
            from dotenv import load_dotenv
            load_dotenv()
        except ImportError:
            pass
        storage_dir = Path(os.getenv("MEDSIGHT_STORAGE_DIR", "data/storage")).expanduser()
        origins = tuple(
            item.strip()
            for item in os.getenv("MEDSIGHT_ALLOWED_ORIGINS", "http://localhost:5173").split(",")
            if item.strip()
        )
        return cls(
            storage_dir=storage_dir,
            max_upload_mb=_positive_int("MEDSIGHT_MAX_UPLOAD_MB", 256),
            max_voxels=_positive_int("MEDSIGHT_MAX_VOXELS", 80_000_000),
            allowed_origins=origins,
            log_level=os.getenv("MEDSIGHT_LOG_LEVEL", "INFO").upper(),
        )

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024
