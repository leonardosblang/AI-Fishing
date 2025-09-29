"""FastAPI application factory."""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from fish_ai.config import get_settings
from fish_ai.presentation import api


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""

    app = FastAPI(title="Fish Foundry", version="0.1.0")
    settings = get_settings()
    app.add_middleware(
        CORSMiddleware,
        allow_origins=['*'],
        allow_credentials=True,
        allow_methods=['*'],
        allow_headers=['*'],
    )
    app.mount("/assets", StaticFiles(directory=settings.assets_root, check_dir=False), name="assets")
    app.include_router(api.router)
    return app


app = create_app()
