"""Adapter around gltfpack mesh optimizer."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from fish_ai.application.ports import OptimizationPort, OptimizationRequest
from fish_ai.config import get_settings
from fish_ai.domain.models import AssetReference
from fish_ai.infrastructure.storage.file_store import FileAssetStore


class GltfpackOptimizer(OptimizationPort):
    """Runs gltfpack with meshopt and KTX2 compression."""

    def __init__(self, store: FileAssetStore, executable: Path | None = None) -> None:
        settings = get_settings()
        self._store = store
        self._executable = Path(executable or settings.gltfpack_path or shutil.which("gltfpack") or "gltfpack")
        self._temp_root = settings.temp_root

    def optimize(self, request: OptimizationRequest) -> AssetReference:
        source = Path(request.source_path)
        if not source.exists():
            raise FileNotFoundError(str(source))
        output = self._temp_root / f"optimized_{source.stem}.glb"
        args = [
            str(self._executable),
            "-i",
            str(source),
            "-o",
            str(output),
            "-cc",
            "-tc",
            "-kn",
            "-km",
        ]
        simplify = request.simplify_ratio or 0.7
        args.extend(["-si", str(simplify)])
        completed = subprocess.run(args, capture_output=True, text=True, check=False)
        if completed.returncode != 0:
            raise RuntimeError(completed.stderr.strip())
        if not output.exists():
            raise RuntimeError("gltfpack failed to emit an output file")
        return self._store.move_file(output, ".glb", "models", "model/gltf-binary")
