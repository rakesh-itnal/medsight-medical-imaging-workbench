from functools import lru_cache

from medsight.settings import Settings
from medsight.storage.volume_store import VolumeStore


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings.from_env()


@lru_cache(maxsize=1)
def get_volume_store() -> VolumeStore:
    settings = get_settings()
    return VolumeStore(settings.storage_dir, settings.max_voxels, settings.max_upload_bytes)
