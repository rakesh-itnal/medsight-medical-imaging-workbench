from datetime import datetime
from pydantic import BaseModel, Field


class VolumeMetadata(BaseModel):
    volume_id: str
    display_name: str
    created_at: datetime
    shape: list[int]
    spacing_mm: list[float]
    orientation: list[str]
    channels: int = Field(ge=1, le=4)
    intensity_min: float
    intensity_max: float
    voxel_count: int


class VolumeListResponse(BaseModel):
    items: list[VolumeMetadata]
    total: int
