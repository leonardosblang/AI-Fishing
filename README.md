# AI Fishing API

AI Fishing is a FastAPI + Celery backend that streams AI-generated fish assets for a Three.js client. The service orchestrates diffusion image generation, multi-stage 3D reconstruction, and glTF optimization behind a clean REST interface.

## Repository Layout

```
api/          FastAPI app, domain + application services, Celery worker
api/src/      Python package (`fish_ai`) with hexagonal architecture modules
api/worker/   Standalone worker entrypoint (`python worker/worker.py`)
tools/        Helper CLIs for Trellis, Hunyuan3D, Stable Fast 3D, model downloader
```

Assets (`assets/`) and checkpoints (`models/`) are intentionally ignored by Git. They are created at runtime and may contain large proprietary binaries.

## Prerequisites

- Python 3.11 or newer
- CUDA-capable GPU (tested with NVIDIA RTX 50-series) and the matching CUDA 12+ drivers
- Redis 6+ (broker + result store for Celery)
- Node.js 20+ if you plan to run the companion web client
- gltfpack 1.2+ binary available on your `PATH` or placed under `tools/gltfpack/`
- Hugging Face CLI (`pip install huggingface_hub[hf_transfer]`)
- `ffmpeg` if you plan to experiment with video/textures (optional)

## Required Credentials & Keys

| Purpose | Variable | Notes |
| --- | --- | --- |
| Hugging Face downloads | `HUGGINGFACE_HUB_TOKEN` | Needed to pull FLUX.1, Trellis, Hunyuan3D, Stable Fast 3D |
| OpenAI captions | `FISH_AI_OPENAI_API_KEY` | Optional; enables `/caption` endpoint via GPT-5 |
| Redis broker/result | `FISH_AI_CELERY_BROKER_URL`, `FISH_AI_CELERY_RESULT_BACKEND`, `FISH_AI_JOB_REPOSITORY_URL` | Defaults target local Redis instances |

Store long-lived tokens in a `.env` file inside `api/` (see below) instead of committing them to Git.

## Environment Configuration

1. Create and activate a virtual environment, then install the project editable:

   ```powershell
   cd api
   python -m venv .venv
   .\.venv\Scripts\activate
   pip install -e .
   ```

2. Copy `.env.example` to `.env` and adjust variables:

   - `FISH_AI_ASSETS_ROOT` / `FISH_AI_MODELS_ROOT` – where outputs and checkpoints live
   - `FISH_AI_FLUX_MODEL_ID` – point to a local FLUX.1 schnell directory or keep the Hugging Face repo ID
   - `FISH_AI_GLPFPACK_PATH` – absolute/relative path to the gltfpack binary if it is not on `PATH`
   - `FISH_AI_DEMO_MODE` – set `true` to avoid GPU workloads and use placeholder images
   - `FISH_AI_LOCAL_MESH_ONLY` – run mesh generation synchronously without Celery/Redis
   - `FISH_AI_OPENAI_API_KEY` – enable GPT-5 captions

3. (Optional) Run the helper script to download checkpoints once you have a Hugging Face token:

   ```powershell
   # Supply the token via env var or pass -TokenPath pointing to a text file that contains the token
   $env:HUGGINGFACE_HUB_TOKEN = "hf_..."
   pwsh tools/download_models.ps1
   ```

   The script pulls:
   - `black-forest-labs/FLUX.1-schnell`
   - `microsoft/trellis-image-large`
   - `Tencent-Hunyuan/Hunyuan3D-2.1`
   - `stabilityai/stable-fast-3d`

   You can reconfigure paths through the `.env` variables if you install models elsewhere.

## Running the Services

- **API:**

  ```powershell
  cd api
  .\.venv\Scripts\activate
  uvicorn fish_ai.presentation.app:app --host 0.0.0.0 --port 8080
  ```

- **Celery worker (GPU workloads):**

  ```powershell
  cd api
  .\.venv\Scripts\activate
  celery -A fish_ai.worker.celery_app.celery_app worker --loglevel=INFO
  ```

  Set `FISH_AI_LOCAL_MESH_ONLY=true` to skip this worker and perform mesh generation in-process (blocking requests).

The API mounts the `assets/` directory at `/assets`, exposes `/image`, `/image-to-3d`, `/jobs/{id}`, `/optimize-gltf`, and `/caption` endpoints, and streams job status from Redis.

## Models and Tools

- **Image generation:** FLUX.1 schnell diffusion pipeline (via `diffusers` + PyTorch). Override `FISH_AI_FLUX_MODEL_ID` to use a local checkout.
- **Mesh reconstruction:**
  - `quality="hq"` -> Trellis image-to-3D pipeline
  - `quality="pbr"` -> Hunyuan3D shape + texture stages
  - `quality="fast"` -> Stable Fast 3D CLI
- **Optimization:** `gltfpack` compresses meshes with Meshopt + KTX2 codecs.
- **Captions (optional):** GPT-5 vision model through the OpenAI Responses API.

The helper CLIs under `tools/` can be swapped out by setting `FISH_AI_TRELLIS_SCRIPT`, `FISH_AI_HUNYUAN_*_SCRIPT`, or `FISH_AI_SF3D_SCRIPT` in `.env`.

## Deployment Notes

- Ensure the `assets/` directory is writable by both API and worker processes.
- Configure Redis with persistence or point the URLs to managed services in production.
- `FISH_AI_MAX_WORKERS` controls concurrency; start with `1` to avoid OOM on smaller GPUs.
- For Docker-based deployments, bake models into a volume and mount `assets/` for persistence.

## Maintainer

Leonardo Lang — <leolang99@gmail.com>
