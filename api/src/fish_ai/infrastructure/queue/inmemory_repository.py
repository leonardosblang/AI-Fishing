"""In-memory job repository for demo mode."""
from __future__ import annotations

import threading
from typing import Dict, Optional

from fish_ai.domain.models import AssetReference, GenerationJob, JobStatus


class InMemoryJobRepository:
    """Stores job state in-memory."""

    def __init__(self) -> None:
        self._jobs: Dict[str, GenerationJob] = {}
        self._lock = threading.Lock()

    def save(self, job: GenerationJob) -> None:
        with self._lock:
            self._jobs[job.id] = job

    def get(self, job_id: str) -> Optional[GenerationJob]:
        with self._lock:
            return self._jobs.get(job_id)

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
