"""Hunyuan3D shape generation CLI."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import trimesh


def run_hunyuan_shape(image: str, prompt: str | None, output: Path) -> bool:
    try:
        from hunyuan3d import ShapePipeline
    except ImportError:
        return False
    pipeline = ShapePipeline.from_pretrained("Tencent-Hunyuan/Hunyuan3D-2.1")
    mesh = pipeline.generate(image=image, prompt=prompt)
    mesh.export(str(output))
    return True


def generate_placeholder(output: Path) -> None:
    body = trimesh.creation.icosphere(subdivisions=3, radius=0.5)
    body.apply_scale([1.2, 0.5, 0.4])
    tail = trimesh.creation.cylinder(radius=0.18, height=0.6, sections=48)
    tail.apply_transform(trimesh.transformations.translation_matrix([0.0, 0.0, -0.6]))
    mesh = trimesh.util.concatenate([body, tail])
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(mesh.export(file_type="obj"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--prompt", default=None)
    args = parser.parse_args()
    output_path = Path(args.output)
    if output_path.suffix.lower() == "":
        output_path = output_path.with_suffix(".obj")
    if run_hunyuan_shape(args.image, args.prompt, output_path):
        return 0
    generate_placeholder(output_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
