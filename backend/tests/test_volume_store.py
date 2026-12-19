import json
import uuid

import numpy as np
import pytest

from medsight.imaging.validation import InvalidVolumeError
from medsight.storage.volume_store import VolumeNotFoundError


def test_create_and_list_volume(store, sample_volume) -> None:
    metadata = store.create_from_array(
        sample_volume,
        np.eye(4),
        (1.0, 1.0, 1.5),
        ("R", "A", "S"),
    )
    assert metadata.channels == 1
    assert metadata.shape == [24, 20, 16]
    assert metadata.volume_id in {item.volume_id for item in store.list_volumes()}
    assert store.load_array(metadata.volume_id).shape == sample_volume.shape


def test_metadata_does_not_return_affine_or_original_filename(store, sample_volume) -> None:
    metadata = store.create_from_array(sample_volume, np.eye(4), (1, 1, 1), ("R", "A", "S"))
    raw = json.loads((store.root / metadata.volume_id / "metadata.json").read_text())
    assert "affine" in raw  # used internally for geometry traceability
    assert "original_filename" not in raw
    assert "affine" not in metadata.model_dump()


def test_rejects_unknown_volume(store) -> None:
    with pytest.raises(VolumeNotFoundError):
        store.get_metadata(str(uuid.uuid4()))


def test_delete_volume(store, sample_volume) -> None:
    metadata = store.create_from_array(sample_volume, np.eye(4), (1, 1, 1), ("R", "A", "S"))
    store.delete(metadata.volume_id)
    with pytest.raises(VolumeNotFoundError):
        store.get_metadata(metadata.volume_id)


def test_rejects_invalid_spacing(store, sample_volume) -> None:
    with pytest.raises(InvalidVolumeError, match="spacing"):
        store.create_from_array(sample_volume, np.eye(4), (1, 0, 1), ("R", "A", "S"))


def test_rejects_non_nifti_extension(store) -> None:
    with pytest.raises(InvalidVolumeError, match="Only .nii"):
        store.ingest_nifti_bytes(b"not-a-volume", "scan.zip")


def test_rejects_oversized_upload_before_parsing(store) -> None:
    with pytest.raises(InvalidVolumeError, match="file-size"):
        store.ingest_nifti_bytes(b"x" * (store.max_upload_bytes + 1), "scan.nii")
