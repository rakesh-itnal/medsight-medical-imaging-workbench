from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    service: str = "medsight-api"
    version: str = "0.1.0"


class VolumeMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid")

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
