"""Configuration management for the fish AI service."""
from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_prefix="FISH_AI_", env_file=".env", env_file_encoding="utf-8")

    api_host: str = Field(default="0.0.0.0")
    api_port: int = Field(default=8080)
    assets_root: Path = Field(default_factory=lambda: Path("..", "assets").resolve())
    models_root: Path = Field(default_factory=lambda: Path("..", "models").resolve())
    temp_root: Path = Field(default_factory=lambda: Path("..", "assets", "tmp").resolve())
    gltfpack_path: Optional[Path] = Field(default=None)
    openai_api_key: Optional[str] = Field(default=None)
    celery_broker_url: str = Field(default="redis://localhost:6379/0")
    celery_result_backend: str = Field(default="redis://localhost:6379/1")
    job_repository_url: str = Field(default="redis://localhost:6379/2")
    job_poll_interval: float = Field(default=5.0)
    flux_model_id: str = Field(default="black-forest-labs/FLUX.1-schnell")
    flux_onnx_model_id: Optional[str] = Field(default="black-forest-labs/FLUX.1-schnell-onnx")
    flux_use_onnx: bool = Field(default=True)
    trellis_model_id: str = Field(default="microsoft/trellis-image-large")
    trellis_script: Optional[str] = Field(default=None)
    hunyuan_shape_model_path: Path = Field(default_factory=lambda: Path("..", "models", "hunyuan3d", "shape").resolve())
    hunyuan_texture_model_path: Path = Field(default_factory=lambda: Path("..", "models", "hunyuan3d", "texture").resolve())
    hunyuan_shape_script: Optional[str] = Field(default=None)
    hunyuan_texture_script: Optional[str] = Field(default=None)
    hunyuan_low_vram: bool = Field(default=True)
    sf3d_repo_path: Path = Field(default_factory=lambda: Path("..", "models", "sf3d").resolve())
    sf3d_script: Optional[str] = Field(default=None)
    max_workers: int = Field(default=1)
    gpu_execution_device: str = Field(default="cuda")
    precision: str = Field(default="bf16")
    local_mesh_only: bool = Field(default=False)
    demo_mode: bool = Field(default=False)

    def ensure_directories(self) -> None:
        """Create filesystem roots if they do not exist."""

        self.assets_root.mkdir(parents=True, exist_ok=True)
        self.temp_root.mkdir(parents=True, exist_ok=True)
        self.models_root.mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings."""

    settings = Settings()
    settings.ensure_directories()
    return settings





