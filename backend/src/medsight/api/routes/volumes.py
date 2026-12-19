from typing import Annotated, Literal

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import Response

from medsight.dependencies import get_settings, get_volume_store
from medsight.imaging.slices import extract_slice, render_png
from medsight.imaging.validation import InvalidVolumeError
from medsight.schemas import VolumeListResponse, VolumeMetadata
from medsight.settings import Settings
from medsight.storage.volume_store import VolumeNotFoundError, VolumeStore

router = APIRouter(prefix="/volumes", tags=["volumes"])


@router.post("", response_model=VolumeMetadata, status_code=status.HTTP_201_CREATED)
async def upload_volume(
    file: Annotated[UploadFile, File(description="NIfTI image (.nii or .nii.gz)")],
    settings: Annotated[Settings, Depends(get_settings)],
    store: Annotated[VolumeStore, Depends(get_volume_store)],
) -> VolumeMetadata:
    filename = file.filename or "upload.nii"
    try:
        content = await file.read(settings.max_upload_bytes + 1)
        if len(content) > settings.max_upload_bytes:
            raise HTTPException(status_code=413, detail="Upload exceeds the configured file-size limit")
        return store.ingest_nifti_bytes(content, filename)
    except InvalidVolumeError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    finally:
        await file.close()


@router.get("", response_model=VolumeListResponse)
def list_volumes(store: Annotated[VolumeStore, Depends(get_volume_store)]) -> VolumeListResponse:
    items = store.list_volumes()
    return VolumeListResponse(items=items, total=len(items))


@router.get("/{volume_id}", response_model=VolumeMetadata)
def get_volume(
    volume_id: str, store: Annotated[VolumeStore, Depends(get_volume_store)]
) -> VolumeMetadata:
    try:
        return store.get_metadata(volume_id)
    except VolumeNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Volume not found") from exc


@router.get("/{volume_id}/slices/{plane}/{slice_index}.png")
def get_slice(
    volume_id: str,
    plane: Literal["axial", "coronal", "sagittal"],
    slice_index: int,
    store: Annotated[VolumeStore, Depends(get_volume_store)],
    channel: int = 0,
) -> Response:
    try:
        volume = store.load_array(volume_id)
        pixels = extract_slice(volume, plane, slice_index, channel)
        content = render_png(pixels)
    except VolumeNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Volume not found") from exc
    except (IndexError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return Response(content=content, media_type="image/png", headers={"Cache-Control": "no-store"})


@router.delete("/{volume_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_volume(
    volume_id: str, store: Annotated[VolumeStore, Depends(get_volume_store)]
) -> Response:
    try:
        store.delete(volume_id)
    except VolumeNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Volume not found") from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
