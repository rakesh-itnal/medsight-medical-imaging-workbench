from __future__ import annotations

from io import BytesIO
from typing import Literal

import numpy as np
from PIL import Image

Plane = Literal["axial", "coronal", "sagittal"]


def plane_length(shape: tuple[int, ...] | list[int], plane: Plane) -> int:
    axis = {"sagittal": 0, "coronal": 1, "axial": 2}[plane]
    return int(shape[axis])


def extract_slice(volume: np.ndarray, plane: Plane, index: int, channel: int = 0) -> np.ndarray:
    data = volume
    if data.ndim == 4:
        if channel < 0 or channel >= data.shape[3]:
            raise IndexError("Channel index is outside the volume")
        data = data[..., channel]
    elif channel != 0:
        raise IndexError("Single-channel volume only supports channel zero")

    axis = {"sagittal": 0, "coronal": 1, "axial": 2}[plane]
    if index < 0 or index >= data.shape[axis]:
        raise IndexError("Slice index is outside the volume")
    plane_data = np.take(data, index, axis=axis)
    return np.rot90(plane_data)


def render_png(slice_array: np.ndarray) -> bytes:
    values = np.asarray(slice_array, dtype=np.float32)
    finite = values[np.isfinite(values)]
    if finite.size == 0:
        raise ValueError("Slice has no finite intensity values")
    low, high = np.percentile(finite, [1.0, 99.0]).tolist()
    if high <= low:
        image_array = np.zeros(values.shape, dtype=np.uint8)
    else:
        scaled = np.clip((values - low) / (high - low), 0.0, 1.0)
        image_array = (scaled * 255.0).astype(np.uint8)
    image = Image.fromarray(image_array, mode="L")
    buffer = BytesIO()
    image.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()
