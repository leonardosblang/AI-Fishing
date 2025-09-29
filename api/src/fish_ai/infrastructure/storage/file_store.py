"""Filesystem backed asset storage."""
from __future__ import annotations

import shutil
import uuid
from pathlib import Path
from typing import BinaryIO

from fish_ai.config import get_settings
from fish_ai.domain.models import AssetReference


class FileAssetStore:
    """Provides persistent storage for generated assets."""

    def __init__(self, root: Path | None = None) -> None:
        settings = get_settings()
        self._root = root or settings.assets_root
        self._root.mkdir(parents=True, exist_ok=True)
        self._temp_root = settings.temp_root
        self._temp_root.mkdir(parents=True, exist_ok=True)

    def _unique_path(self, suffix: str, folder: str) -> Path:
        identifier = uuid.uuid4().hex
        target_dir = self._root / folder
        target_dir.mkdir(parents=True, exist_ok=True)
        return target_dir / f"{identifier}{suffix}"

    def _reference(self, path: Path, content_type: str | None) -> AssetReference:
        relative = path.relative_to(self._root)
        url = f"/assets/{relative.as_posix()}"
        return AssetReference(path=str(path.resolve()), url=url, content_type=content_type)

    def save_image(self, data: bytes, extension: str = ".png") -> AssetReference:
        path = self._unique_path(extension, "images")
        path.write_bytes(data)
        return self._reference(path, "image/png")

    def save_temp(self, stream: BinaryIO, suffix: str) -> Path:
        path = self._unique_path(suffix, "tmp")
        with path.open("wb") as handle:
            shutil.copyfileobj(stream, handle)
        return path

    def save_file(self, data: bytes, suffix: str, folder: str, content_type: str | None = None) -> AssetReference:
        path = self._unique_path(suffix, folder)
        path.write_bytes(data)
        return self._reference(path, content_type)

    def move_file(self, source: Path, suffix: str, folder: str, content_type: str | None = None) -> AssetReference:
        path = self._unique_path(suffix, folder)
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(source), path)
        return self._reference(path, content_type)
