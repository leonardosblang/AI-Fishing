"""Entrypoint for running the FastAPI server."""
import uvicorn

from fish_ai.config import get_settings
from fish_ai.presentation.app import app


if __name__ == "__main__":
    settings = get_settings()
    uvicorn.run(app, host=settings.api_host, port=settings.api_port)
