"""FastAPI router exposing service endpoints."""
from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException

from fish_ai.application.ports import ImageRequest, MeshRequest, OptimizationRequest
from fish_ai.domain.models import JobStatus
from fish_ai.presentation.schemas import (
    CaptionPayload,
    CaptionResponse,
    ImagePayload,
    ImageResponse,
    JobResponse,
    MeshPayload,
    OptimizePayload,
    OptimizeResponse,
)
from fish_ai.utils.container import get_container

router = APIRouter()
container = get_container()


@router.post("/image", response_model=ImageResponse)
def create_image(payload: ImagePayload) -> ImageResponse:
    request = ImageRequest(
        prompt=payload.prompt,
        reference_image=payload.ref_image,
        seed=payload.seed,
        aspect_ratio=payload.aspect,
        steps=payload.steps,
    )
    result = container.image_service.generate(request)
    return ImageResponse(**result)


@router.post("/image-to-3d", response_model=JobResponse, status_code=202)
def enqueue_mesh(payload: MeshPayload) -> JobResponse:
    request = MeshRequest(
        image_path=payload.image_url,
        prompt=payload.prompt,
        quality=payload.quality,
        job_id="",
    )
    job = container.mesh_service.create_job(request)
    return JobResponse(status=job.status.value, job_id=job.id)


@router.get("/jobs/{job_id}", response_model=JobResponse)
def get_job(job_id: str) -> JobResponse:
    job = container.job_service.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    glb_url = job.result.url if job.result else None
    log = job.metadata.logs if job.metadata else None
    return JobResponse(status=job.status.value, job_id=job.id, glb_url=glb_url, log=log)


@router.post("/optimize-gltf", response_model=OptimizeResponse)
def optimize(payload: OptimizePayload) -> OptimizeResponse:
    request = OptimizationRequest(source_path=payload.glb_url, simplify_ratio=payload.simplify_ratio)
    try:
        result = container.optimization_service.optimize(request)
    except Exception as exc:
        logging.getLogger(__name__).exception("Optimization failed for %s", payload.glb_url)
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return OptimizeResponse(glb_url=result["glb_url"], path=result["path"], meshopt=True, ktx2=True)


@router.post("/caption", response_model=CaptionResponse)
def caption(payload: CaptionPayload) -> CaptionResponse:
    if not container.caption_service:
        raise HTTPException(status_code=503, detail="Caption service not configured")
    result = container.caption_service.caption(payload.image_url, payload.prompt)
    return CaptionResponse(**result)
