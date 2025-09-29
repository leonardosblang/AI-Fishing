"""Trellis CLI wrapper with local-weights preference and placeholder fallback."""
from __future__ import annotations

import argparse
import sys
import importlib
from pathlib import Path

import numpy as np
import trimesh



def _resolve_pipeline(local_root: Path):
    """Attempt to import the Trellis image-to-3D pipeline without optional extras."""
    try:
        module = importlib.import_module("trellis.pipelines.trellis_image_to_3d")
    except ImportError:
        return None
    pipeline_cls = getattr(module, "TrellisImageTo3DPipeline", None)
    if pipeline_cls is None:
        return None
    repo_path = local_root / "weights"
    try:
        pipeline = pipeline_cls.from_pretrained(str(repo_path))
    except Exception:
        return None
    try:
        import torch
        if torch.cuda.is_available():
            pipeline.cuda()
        else:
            pipeline.cpu()
    except Exception:
        pass
    return pipeline

def run_trellis(image: str, prompt: str | None, output: Path) -> bool:
    try:
        pipeline = _resolve_pipeline(root)
        if pipeline is None:
            return False
    except ImportError:
        root = Path(__file__).resolve().parents[1]
        local_pkg = root / "models" / "trellis"
        if (local_pkg / "trellis").exists():
            sys.path.insert(0, str(local_pkg))
            try:
                pipeline = _resolve_pipeline(root)
        if pipeline is None:
            return False
            except Exception:
                return False
        else:
            return False
    root = Path(__file__).resolve().parents[1]
    local_repo = root / "models" / "trellis" / "weights"
    if local_repo.exists():
    else:
        pipeline = _resolve_pipeline(root)
    if pipeline is None:
        return False
    mesh = pipeline.generate(image=image, prompt=prompt, output_type="mesh")
    mesh.export_glb(str(output))
    return True


def generate_placeholder(output: Path) -> None:
    body = trimesh.creation.icosphere(subdivisions=4, radius=0.4)
    body.apply_scale([1.6, 0.6, 0.4])
    tail = trimesh.creation.cone(radius=0.25, height=0.7, sections=64)
    tail.apply_transform(
        trimesh.transformations.translation_matrix([0.0, 0.0, -0.55]) @
        trimesh.transformations.rotation_matrix(np.deg2rad(90), [0, 1, 0])
    )
    fin = trimesh.creation.cylinder(radius=0.05, height=1.2, sections=32)
    fin.apply_transform(
        trimesh.transformations.translation_matrix([0.0, 0.3, 0.0]) @
        trimesh.transformations.rotation_matrix(np.deg2rad(90), [1, 0, 0])
    )
    mesh = trimesh.util.concatenate([body, tail, fin])
    colors = np.tile(np.array([255, 140, 0, 255], dtype=np.uint8), (len(mesh.vertices), 1))
    mesh.visual.vertex_colors = colors
    scene = trimesh.Scene(mesh)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(scene.export(file_type="glb"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--prompt", default=None)
    args = parser.parse_args()
    output_path = Path(args.output)
    if output_path.suffix.lower() != ".glb":
        output_path = output_path.with_suffix(".glb")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if run_trellis(args.image, args.prompt, output_path):
        return 0
    generate_placeholder(output_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
