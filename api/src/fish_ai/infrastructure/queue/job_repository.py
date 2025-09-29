"""Redis backed job repository."""
from __future__ import annotations

import json
from typing import Optional

from redis import Redis

from fish_ai.domain.models import AssetReference, GenerationJob, JobStatus


class RedisJobRepository:
    """Persists job state in Redis."""

    def __init__(self, client: Redis, namespace: str = "fish_ai:jobs") -> None:
        self._client = client
        self._namespace = namespace

    def _key(self, job_id: str) -> str:
        return f"{self._namespace}:{job_id}"

    def save(self, job: GenerationJob) -> None:
        payload = job.model_dump(mode="json")
        self._client.set(self._key(job.id), json.dumps(payload))

    def get(self, job_id: str) -> Optional[GenerationJob]:
        raw = self._client.get(self._key(job_id))
        if not raw:
            return None
        data = json.loads(raw)
        return GenerationJob.model_validate(data)

    def mark_running(self, job_id: str) -> None:
        job = self.get(job_id)
        if not job:
            return
        job.mark_running()
        self.save(job)

    def mark_completed(self, job_id: str, asset: AssetReference) -> None:
        job = self.get(job_id)
        if not job:
            return
        job.mark_completed(asset)
        self.save(job)

    def mark_failed(self, job_id: str, message: str) -> None:
        job = self.get(job_id)
        if not job:
            return
        job.mark_failed(message)
        self.save(job)

    def create_pending(self, job: GenerationJob) -> None:
        if job.status != JobStatus.pending:
            job.status = JobStatus.pending
        self.save(job)
