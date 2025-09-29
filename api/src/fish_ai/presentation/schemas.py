"""API schemas for FastAPI layer."""
from __future__ import annotations

from pydantic import BaseModel, Field


class ImagePayload(BaseModel):
    """Request schema for /image endpoint."""

    prompt: str
    ref_image: str | None = Field(default=None, alias="ref_image")
    seed: int | None = None
    aspect: str | None = None
    steps: int | None = None

    class Config:
        populate_by_name = True


class ImageResponse(BaseModel):
    """Response schema for /image endpoint."""

    image_url: str
    path: str


class MeshPayload(BaseModel):
    """Request schema for /image-to-3d endpoint."""

    image_url: str
    prompt: str | None = None
    quality: str = Field(pattern="^(fast|pbr|hq)$")


class JobResponse(BaseModel):
    """Status response for job polling."""

    status: str
    job_id: str
    glb_url: str | None = None
    log: str | None = None


class OptimizePayload(BaseModel):
    """Request schema for /optimize-gltf endpoint."""

    glb_url: str
    simplify_ratio: float | None = Field(default=None, ge=0.1, le=1.0)


class OptimizeResponse(BaseModel):
    """Response schema for optimized glTF."""

    glb_url: str
    path: str
    meshopt: bool = True
    ktx2: bool = True


class CaptionPayload(BaseModel):
    """Request schema for /caption endpoint."""

    image_url: str
    prompt: str | None = None


class CaptionResponse(BaseModel):
    """Response schema for /caption endpoint."""

    caption: str
    model: str
