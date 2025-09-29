"""Celery tasks for GPU workloads."""
from __future__ import annotations

from redis import Redis

from fish_ai.application.ports import MeshRequest
from fish_ai.config import get_settings
from fish_ai.infrastructure.models.mesh import MeshGenerationError, MeshStrategyFactory
from fish_ai.infrastructure.queue.job_repository import RedisJobRepository
from fish_ai.infrastructure.storage.file_store import FileAssetStore
from fish_ai.worker.celery_app import celery_app

_settings = get_settings()
_store = FileAssetStore()
_repository = RedisJobRepository(Redis.from_url(_settings.job_repository_url))
_factory = MeshStrategyFactory()


@celery_app.task(name="fish_ai.worker.tasks.generate_mesh")
def generate_mesh(job_id: str, image_path: str, prompt: str | None, quality: str) -> dict:
    """Execute mesh generation and update job state."""

    _repository.mark_running(job_id)
    request = MeshRequest(image_path=image_path, prompt=prompt, quality=quality, job_id=job_id)
    try:
        strategy = _factory.get(quality)
        output_path = strategy.generate(request)
        asset = _store.move_file(output_path, ".glb", "models", "model/gltf-binary")
        _repository.mark_completed(job_id, asset)
        return {"status": "completed", "path": asset.path}
    except MeshGenerationError as error:
        _repository.mark_failed(job_id, str(error))
        raise
    except Exception as error:
        _repository.mark_failed(job_id, str(error))
        raise
