"""Application ports defining core interactions with infrastructure."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from fish_ai.domain.models import AssetReference, GenerationJob


@dataclass
class ImageRequest:
    """Input parameters for image generation."""

    prompt: str
    reference_image: str | None = None
    seed: int | None = None
    aspect_ratio: str | None = None
    steps: int | None = None


@dataclass
class MeshRequest:
    """Input parameters for 3D mesh generation."""

    image_path: str
    prompt: str | None
    quality: str
    job_id: str = ""


@dataclass
class OptimizationRequest:
    """Input parameters for glTF optimization."""

    source_path: str
    simplify_ratio: float | None


class ImageGeneratorPort(Protocol):
    """Port for generating images from prompts and optional references."""

    def generate(self, request: ImageRequest) -> AssetReference: ...


class MeshGeneratorPort(Protocol):
    """Port for generating meshes from images."""

    def enqueue(self, request: MeshRequest) -> GenerationJob: ...


class OptimizationPort(Protocol):
    """Port for optimizing glTF assets."""

    def optimize(self, request: OptimizationRequest) -> AssetReference: ...


class CaptioningPort(Protocol):
    """Port for generating textual captions."""

    def caption(self, image_path: str, prompt: str | None = None) -> dict: ...


class JobQueryPort(Protocol):
    """Port for reading job state."""

    def get(self, job_id: str) -> GenerationJob | None: ...
