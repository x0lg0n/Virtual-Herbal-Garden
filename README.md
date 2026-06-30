# 🌿 3D HerbVision — AI-Based Medicinal Plant Detection & 3D Reconstruction

> **AI Based Medicinal Plant Detection and 3D Reconstruction (3D HerbVision)**
> An end-to-end pipeline that detects medicinal plant species with YOLOv8, reconstructs
> them in 3D using Neural Radiance Fields (NeRF), and presents them in an interactive
> Three.js web viewer — all wired together through a FastAPI backend.

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.x-orange.svg)](https://pytorch.org/)
[![YOLOv8](https://img.shields.io/badge/Detection-YOLOv8n-green.svg)](https://docs.ultralytics.com/)
[![NeRF](https://img.shields.io/badge/3D-NeRF/Nerfacto-purple.svg)](https://docs.nerf.studio/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-teal.svg)](https://fastapi.tiangolo.com/)
[![Three.js](https://img.shields.io/badge/Viewer-Three.js-black.svg)](https://threejs.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📸 UI Preview

![Virtual Garden AI – User Interface](UI.png)

---

## 🎯 Abstract

The identification and visualization of medicinal plants play an important role in herbal
science and pharmaceutical research. This project presents a **fully automated pipeline**
for AI-based medicinal plant detection and 3D reconstruction from real-world images,
integrating two core components:

1. **2D Detection** — A **YOLOv8n** model trained on a custom dataset of **22 medicinal
   species**, achieving a **mAP@0.5 of 91.9%** and **mAP@0.5:0.95 of 82.5%**.
2. **3D Reconstruction** — **NeRF / Nerfacto** reconstructs high-fidelity 3D models from
   multi-view images with an **SSIM of 0.941**.

The reconstructed models are served in an interactive **Three.js** web environment,
demonstrating a complete end-to-end workflow that bridges automated detection with
high-quality 3D visualization for botanical education and research.

**Keywords:** Virtual Herbal Garden, Medicinal Plant Detection, YOLOv8, Neural Radiance
Fields (NeRF), 3D Visualization, Deep Learning, Computer Vision.

---

## 📊 Key Results

### Detection (YOLOv8n — MedLeaf dataset)

| Metric           | Proposed (YOLOv8n) | Baseline (CNN) |
|------------------|-------------------|----------------|
| **mAP@0.5**      | **91.9%**         | 85.0%          |
| **mAP@0.5:0.95** | **82.5%**         | —              |
| **Precision**    | **93.7%**         | 88.0%          |
| **Recall**       | **87.2%**         | 80.0%          |

### 3D Reconstruction (Nerfacto NeRF)

| Metric   | Value      |
|----------|------------|
| **SSIM** | **0.941**  |
| PSNR     | 27.85 dB   |
| LPIPS    | 0.187      |

Training curves, PR curves, the normalized confusion matrix, and per-class performance
are included in the project report (see [Documentation](#-documentation-and-research)).

---

## 🏗️ System Workflow

```
Input Image / Video
      │
      ▼
┌──────────────┐   ┌──────────────────────────┐
│  YOLOv8n     │──►│  3D Reconstruction       │
│  Detection   │   │  (NeRF / Nerfacto)       │
│  22 species  │   │  30,000 iterations       │
└──────┬───────┘   └────────────┬─────────────┘
       │ species + bbox         │ .glb mesh
       ▼                        ▼
┌───────────────────────────────────────────┐
│          FastAPI backend                  │
│  /detect │ /species │ /models/*.glb       │
└──────────────┬────────────────────────────┘
               │
               ▼
        Three.js Viewer  │
      (OrbitControls,      │
       botanical info)     │
```

1. **Detection (`detection/`)** — Raw images/video frames are processed by YOLOv8n to
   detect and isolate plant species.
2. **Data preparation (`reconstruction/prepare_data.py`)** — Frames are extracted and
   organized into per-species multi-view sets (~75 images per specimen).
3. **Sparse reconstruction (`reconstruction/colmap_runner.py`)** — COLMAP estimates
   camera poses and builds a sparse point cloud.
4. **Dense reconstruction (`reconstruction/nerf_train.py`)** — A CPU-optimized
   Tiny-NeRF model learns a volumetric representation of the plant. The report's
   production path uses **Nerfacto** via the Nerfstudio Colab notebook
   (`NeRF_Model.ipynb`, 30,000 iterations).
5. **Mesh generation (`reconstruction/export_mesh.py`)** — The density field is
   converted to a standard `.glb` mesh via Marching Cubes / Poisson surface
   reconstruction.
6. **API serving (`backend/`)** — FastAPI serves the generated 3D models and species
   metadata.
7. **Visualization (`viewer/`)** — A Three.js web interface fetches data from the API
   and renders the interactive 3D plant models in the browser.

---

## 📊 Dataset

The **MedLeaf** dataset is a custom-curated collection of images covering **22 medicinal
 plant species**, captured across diverse outdoor garden environments.

| Split | Image Count |
|-------|-------------|
| Train | 12,312      |
| Valid | 900         |
| Test  | 900         |
| **Total** | **14,112**   |

- Annotations are YOLO-format `.txt` files (one per image).
- A master `data.yaml` records the split paths and the 22 class names.
- Multi-view sets of ~75 images per specimen are used for NeRF reconstruction.
- Labeled via **Roboflow** (project `medleaf`, version 7).

> The full training notebook, mAP curves, confusion matrix, per-class AP scores, and the
> final `best.pt` weights are available in the
> [**Google Drive training folder**](https://drive.google.com/drive/folders/1_qSfNRRtpCLDDe5sm66W-2PQUi6TKxru).

---

## 🧪 Model Artifacts

**Detection weights (`models/yolo/best.pt`)** are the final YOLOv8n weights trained for
 100 epochs (best checkpoint at epoch 93, early-stopped). They are **not** committed to
 this repository (`.pt` is gitignored). To use them:

1. Download `best.pt` from the [Google Drive folder](https://drive.google.com/drive/folders/1_qSf9kRtpCLDDe5sm66W-2PQUi6TKxru).
2. Place it at `models/yolo/best.pt`.

If the file is absent, `backend/model_loader.py` falls back to the pretrained
 `yolov8n.pt` (COCO) so the API stays functional.

---

## ⚙️ Installation

Install all dependencies (CPU-only, no CUDA) inside a virtual environment:

```bash
# 1. Clone the repository
git clone https://github.com/x0lg0n/Virtual-Herbal-Garden.git
cd virtualgarden

# 2. Create a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate  # Windows

# 3. Install all dependencies (CPU-only)
pip install -r requirements.txt
```

> ⚠️ Do **not** install `torch` with a `+cu118` or any CUDA index URL — this project
> targets CPU-only runtime environments.

---

## 🚀 Running Each Phase

> ⏱️ NeRF training is **slow on CPU (30–90 minutes per species)** — plan accordingly.

### Phase 1 — Medicinal Plant Detection (YOLOv8)

Train the YOLOv8n model on the MedLeaf dataset:

```bash
python detection/train.py
python detection/train.py --epochs 100 --batch 8
```

Run inference on a new image:

```bash
python detection/predict.py --image path/to/plant.jpg
```

Output (stdout):

```json
{"species": "rose", "confidence": 0.87, "bbox": [11, 22, 333, 444]}
```

### Phase 2 — 3D Reconstruction (NeRF + COLMAP)

Extract frames from a plant video:

```bash
python reconstruction/preprocess.py --video path/to/plant_video.mp4
```

Run COLMAP sparse reconstruction (`colmap` must be on `PATH`):

```bash
python reconstruction/colmap_runner.py --scene data/scenes/aloevera
```

Prepare data + camera poses, train NeRF, and export a `.glb` mesh:

```bash
python -m reconstruction.run_all --species aloevera \
        --images_dir data/scenes/aloevera/images
```

To skip COLMAP and use synthetic poses (for a quick test):

```bash
python -m reconstruction.run_all --species aloevera \
        --images_dir data/scenes/aloevera/images --skip_colmap --iterations 500
```

### Phase 3 — Backend API (FastAPI)

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

| Endpoint | Description |
|----------|-------------|
| `POST /detect`  | Upload an image; returns species, confidence, bbox, metadata |
| `GET /species`  | List all 22 supported medicinal plant species |
| `GET /models/{species}.glb` | Download a reconstructed mesh |
| `GET /viewer`   | Serve the Three.js 3D viewer |
| `GET /health`   | Health check + model loaded status |

### Phase 4 — 3D Viewer (Three.js)

The viewer is served automatically by FastAPI at `GET /viewer`, or standalone:

```bash
python -m http.server 3000 --directory viewer/
# then open http://localhost:3000
```

---

## 📁 Folder Structure

```text
virtualgarden/
├── backend/            # FastAPI REST API (species_db.py, main.py)
├── configs/            # YAML configuration files
├── data/               # Raw images, scenes (gitignored)
├── detection/          # YOLOv8 training & inference (train.py, predict.py)
├── models/             # Trained model weights (gitignored)
├── reconstruction/     # 3D reconstruction pipeline (NeRF + COLMAP)
├── tests/              # Unit & integration tests
├── viewer/             # Web-based 3D viewer (Three.js)
├── docs/               # Project report & poster (PDF)
├── UI.png              # UI screenshot
├── README.md           # Project documentation
└── requirements.txt    # Python dependencies
```

---

## 🧪 Testing

```bash
python -m pytest tests/ -v
```

Covers backend route smoke tests and detection utility helpers.

---

## 📚 Documentation and Reporters

| Document | Contents |
|----------|----------|
| [📄 Project Report (`docs/3D-HerbVision-Project-Report.pdf`)](docs/3D-HerbVision-Project-Report.pdf) | Full B.Tech report: background, methodology, implementations, results, discussion |
| [🎓 Project Poster (`docs/3D-HerbVision-Poster.pdf`)](docs/3D-HerbVision-Poster.pdf) | Summary poster for the project |
| [🏗️ Architecture (`docs/ARCHITECTURE.md`)](docs/ARCHITECTURE.md) | How the system's modules connect and the data flow |
| [⚙️ Installation (`docs/INSTALL.md`)](docs/INSTALL.md) | Step-by-step Windows/CPU setup guide |
| [📊 Dataset (`docs/DATASET.md`)](docs/DATASET.md) | MedLeaf dataset layout, splits, annotation format |
| [🧠 Model Card (`docs/MODEL_CARD.md`)](docs/MODEL_CARD.md) | YOLOv8n model details, metrics, limitations |
| **Google Drive — Training Folder** | YOLOv8 training notebook, results, `best.pt` |

**Suggested citation (report):**

```bibtex
@report{kushawaha2026herbvision,
  author       = {Kushawaha, Nikhil and Kunwar, Siddhartha and Trivedi, Vansh and Pandey, Ansh Kumar},
  title        = {AI Based Medical Plant Detection and 3D Reconstruction (3D HerbVision)},
  institution  = {Department of Computer Science & Engineering, Ajay Kumar Garg Engineering College, Ghaziabad},
  school       = {Dr. A.P.J. Abdul Kalam Technical University, Lucknow},
  year         = {2026},
  type         = {B.Tech Project Report},
  note         = {Group ID 2026/AIML-1/GID-50},
}
```

---

## 🧾 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md).

## 🛡️ Security

Report vulnerabilities via our [SECURITY.md](SECURITY.md) policy.

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file
 for details.

---

## 👥 Authors

| Name | Role |
|------|------|
| **Nikhil Kushawaha** | Lead Developer — Detection pipeline, backend, project architecture |
| **Siddhartha Kunwar** | 3D Reconstruction — NeRF training & mesh export |
| **Vansh Trivedi** | Frontend — Three.js viewer & UI |
| **Ansh Kumar Pandey** | Data collection, dataset preparation & validation |

Supervisor: **Ms. Rekha Baghel**, Department of Computer Science & Engineering,
 Ajay Kumar Garg Engineering College, Ghaziabad

📌 B.Tech (AI & ML) — Ajay Kumar Garg Engineering College, Ghaziabad
🔗 GitHub: [github.com/x0lg0n](https://github.com/x0lg0n)

---

## 📢 Acknowledgement

This project was developed as part of the B.Tech in Artificial Intelligence and Machine
 Learning program at **Ajay Kumar Garg Engineering College, Ghaziabad** (affiliated to
 Dr. A.P.J. Abdul Kalam Technical University, Lucknow).

---

<div align="center">

**🌿 Bridging Traditional Wisdom with Modern AI 🌿**

</div>