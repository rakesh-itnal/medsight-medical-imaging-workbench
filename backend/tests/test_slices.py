import numpy as np
import pytest
from PIL import Image
from io import BytesIO

from medsight.imaging.slices import extract_slice, plane_length, render_png


def test_plane_lengths_match_volume_axes() -> None:
    shape = (10, 20, 30)
    assert plane_length(shape, "sagittal") == 10
    assert plane_length(shape, "coronal") == 20
    assert plane_length(shape, "axial") == 30


def test_extracts_each_orthogonal_plane() -> None:
    volume = np.arange(4 * 5 * 6).reshape(4, 5, 6)
    assert extract_slice(volume, "sagittal", 1).shape == (6, 5)
    assert extract_slice(volume, "coronal", 2).shape == (6, 4)
    assert extract_slice(volume, "axial", 3).shape == (5, 4)


def test_selects_channel_from_four_dimensional_volume() -> None:
    volume = np.zeros((4, 5, 6, 2), dtype=np.float32)
    volume[..., 1] = 7
    assert np.all(extract_slice(volume, "axial", 2, channel=1) == 7)


def test_rejects_out_of_range_slice_and_channel() -> None:
    volume = np.zeros((4, 5, 6, 2), dtype=np.float32)
    with pytest.raises(IndexError):
        extract_slice(volume, "axial", 99)
    with pytest.raises(IndexError):
        extract_slice(volume, "axial", 1, channel=2)


def test_render_returns_png_bytes() -> None:
    content = render_png(np.arange(100, dtype=np.float32).reshape(10, 10))
    image = Image.open(BytesIO(content))
    assert image.format == "PNG"
    assert image.size == (10, 10)
