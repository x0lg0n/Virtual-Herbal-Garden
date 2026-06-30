# Changelog

All notable changes to **3D HerbVision** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- MIT License, contributing guide, code of conduct, and security policy.
- Project report & poster added under `docs/`.
- Full README rewrite with detection/reconstruction metrics and dataset stats.
- `docs/ARCHITECTURE.md`, `docs/INSTALL.md`, `docs/DATASET.md`, `docs/MODEL_CARD.md`.
- Dockerfile and docker-compose.yml for the FastAPI backend.

## [1.0.0] — 2026-06-25

### Added
- End-to-end CPU-compatible pipeline: YOLOv8n detection → NeRF reconstruction → Three.js viewer.
- FastAPI backend (`/detect`, `/species`, `/models/{species}.glb`, `/viewer`, `/health`).
- Species metadata database for 22 medicinal plants.
- Unit/integration smoke tests (`tests/`).
- Baseline project scaffold, README, and pinned requirements.

[Unreleased]: https://github.com/x0lg0n/Virtual-Herbal-Garden/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/x0lg0n/Virtual-Herbal-Garden/releases/tag/v1.0.0