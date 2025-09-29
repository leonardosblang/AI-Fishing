# Fish Foundry API

The backend follows a hexagonal architecture:

```
src/fish_ai
├── application    # Use cases invoking domain ports
├── domain         # Aggregates and value objects
├── infrastructure # Adapters for models, storage, queues, optimization, external APIs
├── presentation   # FastAPI layer and schemas
├── utils          # Dependency container
└── worker         # Celery bootstrap and tasks
```

## Environment

Set environment variables via `.env` or OS configuration:

- `FISH_AI_ASSETS_ROOT` – directory for generated images and GLB files (default `../assets`)
- `FISH_AI_MODELS_ROOT` – checkpoints and cloned repos (default `../models`)
- `FISH_AI_CELERY_BROKER_URL` – broker URL (default `redis://localhost:6379/0`)
- `FISH_AI_JOB_REPOSITORY_URL` – Redis database for job metadata (default `redis://localhost:6379/2`)
- `FISH_AI_DEMO_MODE` - placeholder pipelines and in-memory jobs for demos
- `FISH_AI_LOCAL_MESH_ONLY` - run Trellis locally without Celery/Redis (synchronous jobs)
- `FISH_AI_OPENAI_API_KEY` – optional API key for GPT-5 captions
- `FISH_AI_TRELLIS_SCRIPT`, `FISH_AI_HUNYUAN_SHAPE_SCRIPT`, `FISH_AI_HUNYUAN_TEXTURE_SCRIPT`, `FISH_AI_SF3D_SCRIPT` – override CLI paths for 3D pipelines

## Running

```bash
uvicorn fish_ai.presentation.app:app --host 0.0.0.0 --port 8080
celery -A fish_ai.worker.celery_app.celery_app worker --loglevel=INFO
```

To avoid running Redis and Celery, set `FISH_AI_LOCAL_MESH_ONLY=true` and skip the worker command. Mesh generation will run in-process, so API requests will block until Trellis finishes.

## API surface

- `POST /image` – text or image guided generation with FLUX.1
- `POST /image-to-3d` – queues Trellis, Hunyuan3D, or Stable Fast 3D based on `quality`
- `GET /jobs/{id}` – job progress, GLB when ready
- `POST /optimize-gltf` – meshoptimizer compression via `gltfpack`
- `POST /caption` – GPT-5 metadata (optional)

Generated files are served under `/assets`.
