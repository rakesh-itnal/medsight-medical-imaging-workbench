from __future__ import annotations

import numpy as np


class InvalidVolumeError(ValueError):
    """Raised when a candidate volume is not safe to store or inspect."""


def validate_volume_array(array: np.ndarray, max_voxels: int) -> np.ndarray:
    if array.ndim not in (3, 4):
        raise InvalidVolumeError("Only 3D volumes and 4D multi-channel volumes are supported")
    if any(int(size) <= 0 for size in array.shape):
        raise InvalidVolumeError("Volume dimensions must be positive")
    channels = int(array.shape[3]) if array.ndim == 4 else 1
    if channels > 4:
        raise InvalidVolumeError("At most four channels are supported")
    spatial_voxels = int(np.prod(array.shape[:3], dtype=np.int64))
    if spatial_voxels > max_voxels:
        raise InvalidVolumeError(f"Volume exceeds the configured voxel limit ({max_voxels})")
    if not np.issubdtype(array.dtype, np.number):
        raise InvalidVolumeError("Volume must contain numeric voxel values")
    if not np.isfinite(array).all():
        raise InvalidVolumeError("Volume contains NaN or infinite values")
    return np.asarray(array, dtype=np.float32)


def validate_affine(affine: np.ndarray) -> np.ndarray:
    affine_array = np.asarray(affine, dtype=np.float64)
    if affine_array.shape != (4, 4) or not np.isfinite(affine_array).all():
        raise InvalidVolumeError("Volume affine must be a finite 4x4 matrix")
    if abs(float(np.linalg.det(affine_array[:3, :3]))) < 1e-10:
        raise InvalidVolumeError("Volume affine is singular")
    return affine_array
