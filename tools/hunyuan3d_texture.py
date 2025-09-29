"""Hunyuan3D texture synthesis CLI."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import trimesh


def run_hunyuan_texture(shape: Path, output: Path, low_vram: bool) -> bool:
    try:
        from hunyuan3d import TexturePipeline
    except ImportError:
        return False
    pipeline = TexturePipeline.from_pretrained("Tencent-Hunyuan/Hunyuan3D-2.1")
    mesh = pipeline.texture(shape_path=str(shape), low_vram=low_vram)
    mesh.export_glb(str(output))
    return True


def generate_placeholder(shape: Path, output: Path) -> None:
    mesh = trimesh.load(str(shape))
    if not hasattr(mesh, "visual") or mesh.visual.kind != "vertex":
        colors = np.tile(np.array([70, 130, 180, 255], dtype=np.uint8), (len(mesh.vertices), 1))
        mesh.visual.vertex_colors = colors
    scene = trimesh.Scene(mesh)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(scene.export(file_type="glb"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--shape", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--low-vram", action="store_true")
    args = parser.parse_args()
    shape_path = Path(args.shape)
    output_path = Path(args.output)
    if output_path.suffix.lower() != ".glb":
        output_path = output_path.with_suffix(".glb")
    if run_hunyuan_texture(shape_path, output_path, args.low_vram):
        return 0
    generate_placeholder(shape_path, output_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
