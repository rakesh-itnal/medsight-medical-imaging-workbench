import numpy as np
import pytest

from medsight.imaging.validation import InvalidVolumeError, validate_affine, validate_volume_array


def test_accepts_valid_3d_volume() -> None:
    result = validate_volume_array(np.zeros((8, 9, 10), dtype=np.int16), 1000)
    assert result.shape == (8, 9, 10)
    assert result.dtype == np.float32


def test_accepts_four_channel_volume() -> None:
    result = validate_volume_array(np.zeros((8, 9, 10, 4), dtype=np.float32), 1000)
    assert result.shape[-1] == 4


@pytest.mark.parametrize("shape", [(10, 10), (10, 10, 10, 5), (0, 10, 10)])
def test_rejects_unsupported_shapes(shape: tuple[int, ...]) -> None:
    with pytest.raises(InvalidVolumeError):
        validate_volume_array(np.zeros(shape), 100_000)


def test_rejects_non_finite_values() -> None:
    data = np.zeros((4, 4, 4), dtype=np.float32)
    data[0, 0, 0] = np.nan
    with pytest.raises(InvalidVolumeError, match="NaN"):
        validate_volume_array(data, 100)


def test_rejects_large_volume() -> None:
    with pytest.raises(InvalidVolumeError, match="voxel limit"):
        validate_volume_array(np.zeros((10, 10, 10)), 999)


def test_rejects_singular_affine() -> None:
    with pytest.raises(InvalidVolumeError, match="singular"):
        validate_affine(np.zeros((4, 4)))
