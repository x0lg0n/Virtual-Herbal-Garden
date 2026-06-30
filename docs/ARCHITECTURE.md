# Architecture

This document describes the internal architecture of **3D HerbVision** — the
AI-based medicinal plant detection and 3D reconstruction project. The system is a
modular, CPU-compatible pipeline with four top-level packages plus a viewer.

---

## System Overview

```
                         ┌──────────────────────────────┐
 Input image             │         backend (FastAPI)   │
 ───────────────────────▶│  main.py                     │
                         │  · POST /detect              │──┐
                         │  · GET  /species             │  │
                         │  · GET  /models/{s}.glb     │  │
                         │  · GET  /viewer             │  │
                         │  · GET  /health             │  │
                         │  · POST /reconstruct        │  │
                         └──────────┬───────────────────┘  │
                                    │ model_loader          │
                                    ▼                       │
                         ┌────────────────────┐            │
                         │ detection (YOLOv8n)│            │
                         │  train/predict/    │            │
                         │  validate          │            │
                         └────────┬───────────┘            │
                                  │ bbox + class           │
                                  ▼                        │
                         ┌────────────────────┐            │
                         │ reconstruction     │            │
                         │  prepare_data      │──▶ COLMAP  │
                         │  nerf_train        │──▶ NeRF    │
                         │  export_mesh       │──▶ .glb    │
                         │  run_all           │            │
                         └─────────┬──────────┘            │
                                   │ .glb mesh             │
                                   ▼                        │
                         ┌────────────────────┐            │
                         │ viewer (Three.js)  │◀───────────┘
                         │  index.html        │
                         └────────────────────┘
```

## Package Breakdown

### `detection/` — YOLOv8n plant detection

| Module | Purpose |
|--------|---------|
| `train.py` | Downloads the MedLeaf dataset from Roboflow and fine-tunes YOLOv8n (CPU: `device="cpu"`, `batch<=8`) |
| `predict.py` | Single-image inference → JSON `{species, confidence, bbox}` + annotated image |
| `validate.py` | mAP / precision / recall evaluation on the validation split |
| `utils.py` | `load_class_names`, `draw_bbox`, `get_glb_path`, `ensure_dir`, `load_image` |

The trained weights live at `models/yolo/best.pt` (`*.pt` is gitignored). At runtime
`backend/model_loader.py` prefers the trained weights and falls back to pretrained
`yolov8n.pt` (COCO) if absent, so the API never breaks.

### Package `reconstruction/` — 3D reconstruction pipeline

| Module | Purpose |
|--------|---------|
| `preprocess.py` | Extracts frames from a plant video (`every_n` sampling) |
| `colmap_runner.py` | Runs COLMAP SfM to estimate camera poses (needs `colmap` on `PATH`) |
| `prepare_data.py` | Copies images, runs COLMAP, writes NeRF-standard `transforms.json` |
| `nerf_train.py` | Tiny-NeRF training entrypoint (`train_nerf` placeholder; swap for nerfstudio/instant-ngp) |
| `export_mesh.py` | Marching-cubes density → textured `.glb` mesh |
| `run_all.py` | Orchestrator: `prepare_data → train_nerf → export_mesh` |

**Estimated runtime on CPU:** 30–90 minutes per species (dominated by NeRF training).

### `backend/` — FastAPI application

| Module | Purpose |
|--------|---------|
| `main.py` | App factory, lifespan (loads model once), all REST routes |
| `model_loader.py` | CPU-only YOLOv8 singleton + weight fallback logic |
| `species_db.py` | Static metadata for 22 medicinal plant species |
| `cors_config.py` | CORS middleware |
| `routers/` | `detect.py`, `models.py`, `reconstruct.py` (route modules) |
| `schemas/` | Pydantic request/response models |
| `services/` | Business logic (e.g. detection service) |

### `viewer/` — Three.js browser viewer

A single static HTML page (`viewer/index.html`) served by FastAPI at `GET /viewer`.
Uses OrbitControls with rotate / zoom / pan / reset, a species selector, and a
botanical-info side panel populated from the `/species` API.

## Data Flow (end to end)

1. **Capture** — collect ~75 multi-view images per plant specimen.
2. **Detect** — YOLOv8n localizes the plant and returns a bounding box + class.
3. **Prepare** — COLMAP estimates poses → `transforms.json`.
4. **Reconstruct** — NeRF learns a volumetric radiance field from posed images.
5. **Export** — density field is meshed and exported as `.glb`.
6. **Serve** — FastAPI serves `.glb` + metadata to the viewer.
7. **Visualize** — users inspect the 3D model in a browser.

## Directory Layout

```text
.
├── backend/            # FastAPI application
├── configs/            # YAML configs (dataset.yaml, train.yaml)
├── data/               # scenes / datasets (gitignored)
├── detection/          # YOLOv8 detection pipeline
├── models/             # model weights (gitignored)
├── reconstruction/     # NeRF + COLMAP 3D pipeline
├── tests/              # pytest smoke tests
├── viewer/             # Three.js single-page viewer
└── docs/               # project report, poster
```

## Technical Choices

- **CPU-only**: no CUDA paths — `device="cpu"` everywhere; requirements exclude CUDA wheel URLs.
- **Windows-safe paths**: `pathlib.Path` used throughout, no hard-coded slashes.
- **Model fallback**: always keep the API runnable (`best.pt` → pretrained `yolov8n.pt`).
- **Gitignored artifacts**: `*.pt`, `*.glb`, `data/`, `models/` are untracked to keep the repo lightweight.

## Related

- [Dataset documentation](DATASET.md)
- [Model card](MODEL_CARD.md)
- [Installation guide](INSTALL.md)