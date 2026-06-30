# Dataset Documentation — MedLeaf

**MedLeaf** is the custom-curated dataset used to train the 22-species YOLOv8n
detection model in **3D HerbVision**. It contains real-world images of medicinal
plant species captured across diverse outdoor garden environments.

---

## Summary

| Property | Value |
|----------|-------|
| **Name** | MedLeaf |
| **Task** | Object detection (single-class-per-instance) |
| **Classes** | 22 medicinal plant species |
| **Total images** | 14,112 |
| **Annotation format** | YOLO (`.txt` per image) |
| **Splits (80:10:10)** | Train 12,312 · Valid 900 · Test 900 |
| **Source** | Roboflow project `medleaf`, version 7 |
| **Creation** | Data collected in a garden, labeled via Roboflow |

## Class List

As trained (from the model's `.names`):

```
Aloevera, Alpinia-Galanga, Amaranthus-Viridis, Artocarpus-Jackfruit-,
Basale, Betel, Carissa-Karanda, Curry, Drumstick, Ficus-Auriculata,
Hibiscus, Indian-mustard, Jamaica-Cherry, Jasmine, Lemon, Mango, Mint,
NEEM, Nerium-Oleander, Nyctanthes-Parijata, Peepal-Tree, Tulsi
```

## Split Sizes

| Split | Images |
|-------|--------|
| Train | 12,312 |
| Valid | 900    |
| Test  | 900    |
| **Total** | **14,112** |

## Annotation Format

Each image `<name>.jpg` has a sibling `<name>.txt` with one line per instance in
YOLO format:

```
<class_index> <x_center> <y_center> <width> <height>
```

All values are normalized to `[0, 1]`. A master `data.yaml` lists the split paths
and class names in index order.

## Augmentation & Preprocessing

- Images resized to 640×640 (`imgsz=640`).
- Standard Ultralytics augmentation (mosaic, HSV shifts, scaling, flipping)
  at training time.
- Transfer learning from COCO-pretrained YOLOv8n backbone.

## Accessibility

- **On-box copy:** `data/` (gitignored) after downloading via
  `python detection/train.py` (which pulls from Roboflow).
- **Roboflow source:** project `medleaf`, version 7, workspace
  `medicinal-plants-snwoh`.
- **Quoted citation** in the project report's dataset chapter.

## License & Attribution

The dataset was assembled by the project team for educational research. If you
redistribute or publish it, please cite the project report (see
[README citation](../README.md#documentation-and-research)).

## Related

- [Architecture](ARCHITECTURE.md)
- [Model card](MODEL_CARD.md)
- [Installation](INSTALL.md)