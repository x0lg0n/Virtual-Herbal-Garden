# Installation Guide

This guide walks you through setting up **3D HerbVision** on Windows (native, not
WSL) with CPU-only torch. The same steps work on Linux/macOS with minor path changes.

---

## 1. Prerequisites

| Tool | Version | Notes |
|------|---------|-------|
| **Python** | 3.10+ | Download from [python.org](https://www.python.org/downloads/) |
| **COLMAP** | Latest | Required only for 3D reconstruction; [install guide](#4-install-colmap-optional) |
| **Git** | Latest | Download from [git-scm.com](https://git-scm.com/download/win) |

> No GPU required — all phases run on CPU. A modern multi-core CPU is recommended.

---

## 2. Clone & create a virtual environment

```powershell
# 1. Clone the repository
git clone https://github.com/x0lg0n/Virtual-Herbal-Garden.git
cd Virtual-Herbal-Garden

# 2. Create & activate a virtual environment
python -m venv venv
venv\Scripts\activate       # Windows (PowerShell/CMD)
```

> On Linux/macOS: `source venv/bin/activate`

---

## 3. Install dependencies

```powershell
# CPU-only install — do NOT use a +cu118 (CUDA) index URL.
pip install -r requirements.txt
```

This installs: PyTorch (CPU), Ultralytics YOLOv8, OpenCV, FastAPI, NeRF tooling
(open3d, trimesh), scipy/scikit-image, and tqdm.

> Trouble? If `torch` download is slow, use a mirror or the official CPU index:
> `pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu`

---

## 4. Get the trained model (optional but recommended)

The 22-species weights (`models/yolo/best.pt`) are not committed (`*.pt` gitignored).

1. Download `best.pt` from the
   [Google Drive training folder](https://drive.google.com/drive/folders/1_qSfNRRtpCLDDe5sm66W-2PQUi6TKxru).
2. Save it to `models/yolo/best.pt`.

If you skip this, the backend transparently falls back to pretrained `yolov8n.pt`
(COCO) so detection still works (but won't recognize the 22 medicinal classes).

---

## 5. Verify the install

```powershell
# Run the test suite
python -m pytest tests/ -v
```

Expected result: 4 passed.

---

## 6. Run the backend

```powershell
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

- API docs (Swagger): <http://localhost:8000/docs>
- 3D Viewer: <http://localhost:8000/viewer>

---

## 7. Extra tools

### Install COLMAP (optional)

Needed only for real camera-pose estimation in the reconstruction stage:

1. Download the Windows pre-built binary: <https://demuc.de/colmap/> (or COLMAP 3.9+ from <https://colmap.github.io/install.html>).
2. Extract the ZIP, e.g. to `C:\colmap`.
3. Add `C:\colmap\bin` to your **System PATH**.
4. Restart your terminal and verify:

   ```powershell
   colmap --version
   ```

### Video tools (optional)

If you feed plant videos, install **ffmpeg** (<https://ffmpeg.org/download.html>)
and add it to `PATH` for `reconstruction/preprocess.py`.

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `torch` installs CUDA build | Use the CPU index (see step 3) |
| `colmap: command not found` | Install/bring `colmap.exe` onto `PATH` |
| Pool exhausted / slow detection | Reduce `batch` in `detection/train.py` |
| NeRF too slow on CPU | Lower `--iterations` / `--img_wh` in `run_all` |
| Port 8000 in use | Run `--port 8001` |

---

## Related

- [Architecture](ARCHITECTURE.md)
- [Dataset documentation](DATASET.md)
- [Model card](MODEL_CARD.md)