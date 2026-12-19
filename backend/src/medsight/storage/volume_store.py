from __future__ import annotations

import json
import logging
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

from medsight.imaging.validation import InvalidVolumeError, validate_affine, validate_volume_array
from medsight.schemas import VolumeMetadata

logger = logging.getLogger(__name__)


class VolumeNotFoundError(FileNotFoundError):
    pass


class VolumeStore:
    def __init__(self, root: Path, max_voxels: int, max_upload_bytes: int) -> None:
        self.root = root.expanduser().resolve()
        self.max_voxels = max_voxels
        self.max_upload_bytes = max_upload_bytes
        self.root.mkdir(parents=True, exist_ok=True)

    def ingest_nifti_bytes(self, content: bytes, filename: str) -> VolumeMetadata:
        if len(content) > self.max_upload_bytes:
            raise InvalidVolumeError("Upload exceeds the configured file-size limit")
        lowered = filename.lower()
        if not (lowered.endswith(".nii") or lowered.endswith(".nii.gz")):
            raise InvalidVolumeError("Only .nii and .nii.gz uploads are accepted")
        try:
            import nibabel as nib
        except ImportError as exc:  # pragma: no cover - tested through error path if missing
            raise RuntimeError("NIfTI support is unavailable; install the backend dependencies") from exc

        suffix = ".nii.gz" if lowered.endswith(".nii.gz") else ".nii"
        with tempfile.TemporaryDirectory(prefix="medsight-upload-") as temp_dir:
            candidate = Path(temp_dir) / f"upload{suffix}"
            candidate.write_bytes(content)
            try:
                image = nib.load(str(candidate), mmap=False)
                shape = tuple(int(value) for value in image.shape)
                if len(shape) not in (3, 4) or any(value <= 0 for value in shape):
                    raise InvalidVolumeError("Only non-empty 3D and 4D NIfTI volumes are supported")
                if int(np.prod(shape[:3], dtype=np.int64)) > self.max_voxels:
                    raise InvalidVolumeError(f"Volume exceeds the configured voxel limit ({self.max_voxels})")
                if len(shape) == 4 and shape[3] > 4:
                    raise InvalidVolumeError("At most four channels are supported")
                affine = validate_affine(image.affine)
                array = np.asanyarray(image.dataobj)
                zooms = tuple(float(item) for item in image.header.get_zooms()[:3])
                orientation = tuple(str(item) for item in nib.aff2axcodes(affine))
            except Exception as exc:
                if isinstance(exc, InvalidVolumeError):
                    raise
                raise InvalidVolumeError("The uploaded file is not a readable NIfTI volume") from exc

        return self.create_from_array(array, affine, zooms, orientation)

    def create_from_array(
        self,
        array: np.ndarray,
        affine: np.ndarray,
        spacing_mm: tuple[float, float, float] | list[float],
        orientation: tuple[str, str, str] | list[str],
    ) -> VolumeMetadata:
        volume = validate_volume_array(array, self.max_voxels)
        affine_array = validate_affine(affine)
        if len(spacing_mm) != 3 or any(not np.isfinite(float(value)) or float(value) <= 0 for value in spacing_mm):
            raise InvalidVolumeError("Voxel spacing must contain three positive finite values")
        if len(orientation) != 3:
            raise InvalidVolumeError("Orientation must contain three axis codes")

        volume_id = str(uuid.uuid4())
        volume_dir = self.root / volume_id
        volume_dir.mkdir(parents=False, exist_ok=False)
        temp_array = volume_dir / "volume.npy.tmp"
        final_array = volume_dir / "volume.npy"
        try:
            with temp_array.open("wb") as handle:
                np.save(handle, volume, allow_pickle=False)
            temp_array.replace(final_array)
            minimum = float(np.min(volume))
            maximum = float(np.max(volume))
            spatial_voxels = int(np.prod(volume.shape[:3], dtype=np.int64))
            metadata: dict[str, Any] = {
                "volume_id": volume_id,
                "display_name": f"Research volume {volume_id[:8]}",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "shape": [int(value) for value in volume.shape],
                "spacing_mm": [float(value) for value in spacing_mm],
                "orientation": [str(value) for value in orientation],
                "channels": int(volume.shape[3]) if volume.ndim == 4 else 1,
                "intensity_min": minimum,
                "intensity_max": maximum,
                "voxel_count": spatial_voxels,
                "affine": affine_array.tolist(),
            }
            metadata_path = volume_dir / "metadata.json.tmp"
            metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
            metadata_path.replace(volume_dir / "metadata.json")
        except Exception:
            for child in volume_dir.iterdir():
                child.unlink(missing_ok=True)
            volume_dir.rmdir()
            raise
        return self._public_metadata(metadata)

    def list_volumes(self) -> list[VolumeMetadata]:
        records: list[VolumeMetadata] = []
        for metadata_path in sorted(self.root.glob("*/metadata.json")):
            try:
                metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
                records.append(self._public_metadata(metadata))
            except (OSError, ValueError, KeyError, TypeError):
                logger.warning("Skipping unreadable volume metadata at %s", metadata_path)
        return records

    def get_metadata(self, volume_id: str) -> VolumeMetadata:
        volume_dir = self._volume_dir(volume_id)
        path = volume_dir / "metadata.json"
        if not path.is_file():
            raise VolumeNotFoundError(volume_id)
        try:
            metadata = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise VolumeNotFoundError(volume_id) from exc
        return self._public_metadata(metadata)

    def load_array(self, volume_id: str) -> np.ndarray:
        volume_dir = self._volume_dir(volume_id)
        path = volume_dir / "volume.npy"
        if not path.is_file():
            raise VolumeNotFoundError(volume_id)
        return np.load(path, allow_pickle=False, mmap_mode="r")

    def delete(self, volume_id: str) -> None:
        volume_dir = self._volume_dir(volume_id)
        if not (volume_dir / "metadata.json").is_file():
            raise VolumeNotFoundError(volume_id)
        for child in volume_dir.iterdir():
            if child.is_file():
                child.unlink()
        volume_dir.rmdir()

    def _volume_dir(self, volume_id: str) -> Path:
        try:
            parsed_id = uuid.UUID(volume_id)
        except (ValueError, AttributeError) as exc:
            raise VolumeNotFoundError(volume_id) from exc
        candidate = (self.root / str(parsed_id)).resolve()
        if candidate.parent != self.root:
            raise VolumeNotFoundError(volume_id)
        return candidate

    @staticmethod
    def _public_metadata(metadata: dict[str, Any]) -> VolumeMetadata:
        return VolumeMetadata.model_validate({key: value for key, value in metadata.items() if key != "affine"})
