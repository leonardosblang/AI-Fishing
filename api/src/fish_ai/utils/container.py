"""Service container for dependency resolution."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

from redis import Redis

from fish_ai.application.services import (
    CaptionService,
    ImageService,
    JobService,
    MeshService,
    OptimizationService,
)
from fish_ai.infrastructure.external.openai_captioner import OpenAICaptioner
from fish_ai.infrastructure.models.flux import FluxImageGenerator
from fish_ai.infrastructure.models.flux_stub import PlaceholderImageGenerator
from fish_ai.infrastructure.optimization.gltfpack import GltfpackOptimizer
from fish_ai.infrastructure.queue.job_repository import RedisJobRepository
from fish_ai.infrastructure.queue.inmemory_repository import InMemoryJobRepository
from fish_ai.infrastructure.queue.mesh_generator import CeleryMeshGenerator
from fish_ai.infrastructure.queue.local_mesh_generator import LocalMeshGenerator
from fish_ai.infrastructure.storage.file_store import FileAssetStore
from fish_ai.worker.celery_app import celery_app
from fish_ai.config import get_settings


@dataclass
class Container:
    """Aggregated application services."""

    image_service: ImageService
    mesh_service: MeshService
    optimization_service: OptimizationService
    job_service: JobService
    caption_service: CaptionService | None
    job_repository: object


@lru_cache(maxsize=1)
def get_container() -> Container:
    """Instantiate and cache service dependencies."""

    settings = get_settings()
    store = FileAssetStore()
    if settings.demo_mode:
        image_generator = PlaceholderImageGenerator(store)
        job_repository = InMemoryJobRepository()
        mesh_backend = LocalMeshGenerator(job_repository)
    else:
        image_generator = FluxImageGenerator(store)
        if settings.local_mesh_only:
            job_repository = InMemoryJobRepository()
            mesh_backend = LocalMeshGenerator(job_repository)
        else:
            job_repository = RedisJobRepository(Redis.from_url(settings.job_repository_url))
            mesh_backend = CeleryMeshGenerator(celery_app, job_repository)
    image_service = ImageService(image_generator)
    mesh_service = MeshService(mesh_backend)
    optimization_service = OptimizationService(GltfpackOptimizer(store))
    job_service = JobService(job_repository)
    caption_service = None
    try:
        caption_service = CaptionService(OpenAICaptioner())
    except ValueError:
        caption_service = None
    return Container(
        image_service=image_service,
        mesh_service=mesh_service,
        optimization_service=optimization_service,
        job_service=job_service,
        caption_service=caption_service,
        job_repository=job_repository,
    )

