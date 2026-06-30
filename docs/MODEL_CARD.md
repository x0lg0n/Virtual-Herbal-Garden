# Model Card — YOLOv8n Medicinal Plant Detector

This model card follows the
[Model Cards for Model Reporting](https://arxiv.org/abs/1810.03993) framework for
the detection component of **3D HerbVision**.

---

## Model Overview

| Field | Value |
|-------|-------|
| **Model architecture** | YOLOv8n (Ultralytics) |
| **Task** | Object detection — medicinal plant species |
| **Training data** | [MedLeaf dataset](DATASET.md) (22 species, 14,112 images) |
| **Weights file** | `models/yolo/best.pt` |
| **Checkpoint** | Best epoch (early-stopped at ~epoch 93) |
| **Runtime** | CPU-only (`device="cpu"`) |

## Intended Use

- Detection and bounding-box localization of **22 Indian medicinal plant species**
  in garden / outdoor photography.
- Academic, educational, and research use — e.g., building an interactive botanical
  3D garden.
- Downstream integration into the [3D reconstruction](../reconstruction) NeRF pipeline.

## Out-of-Scope Uses

- **Medical diagnosis** — plant identifications must not be used for any
  therapeutic or clinical decisions without expert verification.
- Species outside the 22 trained classes.
- Very low-light, severely occluded, or heavily cropped imagery without re-tuning.

## Performance

### Detection (YOLOv8n on MedLeaf test split)

| Metric | Value |
|--------|-------|
| **mAP@0.5** | **91.9%** |
| **mAP@0.5:0.95** | **82.5%** |
| **Precision** | **93.7%** |
| **Recall** | **87.2%** |

Per-class PR curves, the normalized confusion matrix, and training loss curves are
reported in the [project report](../docs/3D-HerbVision-Project-Report.pdf).

### 3D Reconstruction (Nerfacto NeRF)

| Metric | Value |
|--------|-------|
| **SSIM** | **0.941** |
| PSNR | 27.85 dB |
| LPIPS | 0.187 |

## Training Details

- **Base model:** `yolov8n.pt` pretrained on COCO (transfer learning).
- **Epochs:** 100 (early stop at best checkpoint ~93).
- **Batch size:** 16 · **Image size:** 640.
- **Optimizer:** Adam (Ultralytics `optimizer: auto`) with cosine LR decay.
- **Augmentation:** mosaic, HSV shifts, random scale/flip (Ultralytics defaults).
- **NMS:** IoU 0.45 · **Conf threshold:** 0.25.
- Full config: [`configs/train.yaml`](/configs/train.yaml) and the report's
  `args.yaml`.

## Quantitative Analysis

- Strong diagonal concentration in the confusion matrix; background class cleanly
  separated from all species.
- Tulsi and Neem (morphologically distinctive) achieve near-perfect per-class recall.
- Expected confusions: morphologically similar broad-leaf species (e.g., Mango vs.
  adjacent species with elliptical leaves).

## Limitations

- 22-species taxonomy — limited generalization to unseen species.
- Detection reliability depends on garden-like, well-lit captures.
- NeRF reconstruction requires ~75 multi-view images per specimen.

## Ethical Considerations

- Plant identifications are **not** medical advice; always verify with a qualified
  expert before any use.
- Dataset reflects a specific garden ecosystem (geographic bias).
- Educational use is encouraged; deployment targets are research/education.

## Trade-offs & Recommendations

- For production, retrain on a larger, geographically diverse dataset.
- Add a per-class confidence floor to reduce false positives on rare classes.
- Consider evaluating across lighting conditions before field deployment.

## Related

- [Architecture](ARCHITECTURE.md)
- [Dataset documentation](DATASET.md)
- [Installation](INSTALL.md)