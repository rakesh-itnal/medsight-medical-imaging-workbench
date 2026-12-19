import numpy as np


def _create_volume(store, sample_volume):
    return store.create_from_array(sample_volume, np.eye(4), (1.0, 1.0, 1.0), ("R", "A", "S"))


def test_health_endpoint(client) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_list_volumes_endpoint(client, store, sample_volume) -> None:
    _create_volume(store, sample_volume)
    response = client.get("/api/v1/volumes")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_get_volume_and_slice_endpoints(client, store, sample_volume) -> None:
    metadata = _create_volume(store, sample_volume)
    detail = client.get(f"/api/v1/volumes/{metadata.volume_id}")
    assert detail.status_code == 200
    image = client.get(f"/api/v1/volumes/{metadata.volume_id}/slices/axial/0.png")
    assert image.status_code == 200
    assert image.headers["content-type"] == "image/png"


def test_unknown_volume_returns_404(client) -> None:
    response = client.get("/api/v1/volumes/00000000-0000-4000-8000-000000000000")
    assert response.status_code == 404


def test_invalid_slice_index_returns_422(client, store, sample_volume) -> None:
    metadata = _create_volume(store, sample_volume)
    response = client.get(f"/api/v1/volumes/{metadata.volume_id}/slices/axial/999.png")
    assert response.status_code == 422


def test_delete_endpoint(client, store, sample_volume) -> None:
    metadata = _create_volume(store, sample_volume)
    response = client.delete(f"/api/v1/volumes/{metadata.volume_id}")
    assert response.status_code == 204
    assert client.get(f"/api/v1/volumes/{metadata.volume_id}").status_code == 404
