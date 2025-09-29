"""Domain models for fish generation workflows."""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Dict, Optional

from pydantic import BaseModel, Field


class JobStatus(str, Enum):
    """Enumeration of job lifecycle states."""

    pending = "pending"
    running = "running"
    completed = "completed"
    failed = "failed"


class AssetReference(BaseModel):
    """Filesystem reference to an exported asset."""

    path: str
    url: Optional[str] = None
    content_type: Optional[str] = None


class JobMetadata(BaseModel):
    """Metadata associated with a job execution."""

    logs: Optional[str] = None
    extra: Dict[str, str] = Field(default_factory=dict)


class GenerationJob(BaseModel):
    """Aggregate representing an asynchronous generation job."""

    id: str
    status: JobStatus = Field(default=JobStatus.pending)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    payload: Dict[str, str] = Field(default_factory=dict)
    result: Optional[AssetReference] = None
    metadata: Optional[JobMetadata] = None

    def mark_running(self) -> None:
        """Transition the job into the running state."""

        self.status = JobStatus.running
        self.updated_at = datetime.utcnow()

    def mark_completed(self, asset: AssetReference) -> None:
        """Transition the job into the completed state with a result reference."""

        self.status = JobStatus.completed
        self.result = asset
        self.updated_at = datetime.utcnow()

    def mark_failed(self, message: str) -> None:
        """Transition the job into the failed state with an error message."""

        self.status = JobStatus.failed
        self.metadata = JobMetadata(logs=message)
        self.updated_at = datetime.utcnow()
