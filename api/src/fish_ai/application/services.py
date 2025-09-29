"""Application services orchestrating domain logic."""
from __future__ import annotations

from fish_ai.application.ports import (
    CaptioningPort,
    ImageGeneratorPort,
    ImageRequest,
    JobQueryPort,
    MeshGeneratorPort,
    MeshRequest,
    OptimizationPort,
    OptimizationRequest,
)
from fish_ai.domain.models import GenerationJob


class ImageService:
    """Use case for generating concept art images."""

    def __init__(self, generator: ImageGeneratorPort) -> None:
        self._generator = generator

    def generate(self, request: ImageRequest) -> dict:
        asset = self._generator.generate(request)
        return {"image_url": asset.url or asset.path, "path": asset.path}


class MeshService:
    """Use case for spawning mesh generation jobs."""

    def __init__(self, generator: MeshGeneratorPort) -> None:
        self._generator = generator

    def create_job(self, request: MeshRequest) -> GenerationJob:
        return self._generator.enqueue(request)


class OptimizationService:
    """Use case for running mesh optimization."""

    def __init__(self, optimizer: OptimizationPort) -> None:
        self._optimizer = optimizer

    def optimize(self, request: OptimizationRequest) -> dict:
        asset = self._optimizer.optimize(request)
        return {"glb_url": asset.url or asset.path, "path": asset.path}


class CaptionService:
    """Use case for generating textual descriptions."""

    def __init__(self, captioner: CaptioningPort) -> None:
        self._captioner = captioner

    def caption(self, image_path: str, prompt: str | None = None) -> dict:
        return self._captioner.caption(image_path, prompt)


class JobService:
    """Use case for querying asynchronous jobs."""

    def __init__(self, job_query: JobQueryPort) -> None:
        self._job_query = job_query

    def get_job(self, job_id: str) -> GenerationJob | None:
        return self._job_query.get(job_id)
