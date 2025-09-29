"""Celery backed mesh generation adapter."""
from __future__ import annotations

import uuid

from celery import Celery

from fish_ai.application.ports import MeshGeneratorPort, MeshRequest
from fish_ai.domain.models import GenerationJob
from fish_ai.infrastructure.queue.job_repository import RedisJobRepository


class CeleryMeshGenerator(MeshGeneratorPort):
    """Schedules mesh generation jobs on Celery."""

    def __init__(self, celery_app: Celery, repository: RedisJobRepository) -> None:
        self._celery = celery_app
        self._repository = repository

    def enqueue(self, request: MeshRequest) -> GenerationJob:
        job_id = uuid.uuid4().hex
        job = GenerationJob(id=job_id, payload={"quality": request.quality, "image_path": request.image_path})
        self._repository.create_pending(job)
        self._celery.send_task(
            "fish_ai.worker.tasks.generate_mesh",
            kwargs={
                "job_id": job_id,
                "image_path": request.image_path,
                "prompt": request.prompt,
                "quality": request.quality,
            },
        )
        return job
