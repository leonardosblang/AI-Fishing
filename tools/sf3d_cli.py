"""Stable Fast 3D CLI with placeholder fallback."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import trimesh


def run_sf3d(image: str, prompt: str | None, output: Path, fmt: str) -> bool:
    try:
        from stable_fast_3d import StableFast3DPipeline
    except ImportError:
        return False
    pipeline = StableFast3DPipeline.from_pretrained("stabilityai/stable-fast-3d")
    mesh = pipeline.generate(image=image, prompt=prompt)
    output.parent.mkdir(parents=True, exist_ok=True)
    mesh.export(str(output))
    return True


def generate_placeholder(output: Path, fmt: str) -> None:
    body = trimesh.creation.icosphere(subdivisions=2, radius=0.45)
    body.apply_scale([1.1, 0.5, 0.35])
    dorsal = trimesh.creation.cone(radius=0.1, height=0.4, sections=32)
    dorsal.apply_transform(
        trimesh.transformations.translation_matrix([0.0, 0.3, 0.0]) @
        trimesh.transformations.rotation_matrix(np.deg2rad(-90), [1, 0, 0])
    )
    mesh = trimesh.util.concatenate([body, dorsal])
    colors = np.tile(np.array([30, 144, 255, 255], dtype=np.uint8), (len(mesh.vertices), 1))
    mesh.visual.vertex_colors = colors
    output.parent.mkdir(parents=True, exist_ok=True)
    if fmt == "glb":
        output.write_bytes(trimesh.Scene(mesh).export(file_type="glb"))
    else:
        output.write_text(mesh.export(file_type=fmt))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--prompt", default=None)
    parser.add_argument("--format", default="glb")
    args = parser.parse_args()
    output_path = Path(args.output)
    fmt = args.format.lower()
    if fmt == "glb" and output_path.suffix.lower() != ".glb":
        output_path = output_path.with_suffix(".glb")
    if run_sf3d(args.image, args.prompt, output_path, fmt):
        return 0
    generate_placeholder(output_path, fmt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
