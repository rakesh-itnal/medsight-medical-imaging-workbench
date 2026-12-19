from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

from medsight.dependencies import get_settings, get_volume_store
from medsight.main import app
from medsight.settings import Settings
from medsight.storage.volume_store import VolumeStore


@pytest.fixture()
def store(tmp_path: Path) -> VolumeStore:
    return VolumeStore(tmp_path / "volumes", max_voxels=100_000, max_upload_bytes=2_000_000)


@pytest.fixture()
def sample_volume() -> np.ndarray:
    x, y, z = np.mgrid[:24, :20, :16]
    return ((x - 12) ** 2 + (y - 10) ** 2 + (z - 8) ** 2).astype(np.float32)


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, store: VolumeStore) -> TestClient:
    settings = Settings(
        storage_dir=tmp_path / "volumes",
        max_upload_mb=2,
        max_voxels=100_000,
        allowed_origins=("http://localhost:5173",),
        log_level="INFO",
    )
    monkeypatch.setattr("medsight.api.routes.volumes.get_settings", lambda: settings)
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[get_volume_store] = lambda: store
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
