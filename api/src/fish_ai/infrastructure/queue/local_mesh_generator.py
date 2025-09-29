"""Local mesh generator executing synchronously for demo mode."""
from __future__ import annotations

import uuid

from fish_ai.application.ports import MeshGeneratorPort, MeshRequest
from fish_ai.domain.models import GenerationJob
from fish_ai.infrastructure.models.mesh import MeshStrategyFactory
from fish_ai.infrastructure.storage.file_store import FileAssetStore


class LocalMeshGenerator(MeshGeneratorPort):
    """Runs mesh generation synchronously and returns completed jobs."""

    def __init__(self, repository) -> None:
        self._repository = repository
        self._factory = MeshStrategyFactory()
        self._store = FileAssetStore()

    def enqueue(self, request: MeshRequest) -> GenerationJob:
        job_id = uuid.uuid4().hex
        job = GenerationJob(id=job_id, payload={"quality": request.quality, "image_path": request.image_path})
        self._repository.create_pending(job)
        self._repository.mark_running(job_id)
        strategy = self._factory.get(request.quality)
        output_path = strategy.generate(request)
        asset = self._store.move_file(output_path, ".glb", "models", "model/gltf-binary")
        self._repository.mark_completed(job_id, asset)
        return self._repository.get(job_id)
