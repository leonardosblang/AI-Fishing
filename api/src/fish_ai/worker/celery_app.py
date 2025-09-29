"""Celery application bootstrap."""
from __future__ import annotations

from celery import Celery

from fish_ai.config import get_settings

settings = get_settings()

celery_app = Celery("fish_ai")
celery_app.conf.update(
    broker_url=settings.celery_broker_url,
    result_backend=settings.celery_result_backend,
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    worker_max_tasks_per_child=10,
    broker_connection_retry_on_startup=True,
)

__all__ = ["celery_app"]
