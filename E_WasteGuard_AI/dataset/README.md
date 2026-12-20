# Dataset — E-WasteGuard AI

This folder defines the **structure and format** the custom YOLO model
expects. It does **not** ship with real images or annotations — no dataset
of copyrighted/collected e-waste photos was fabricated for this deliverable.
You must populate it with real, legally-sourced images before training.

## Structure

```
dataset/
├── data.yaml
├── images/{train,val,test}/
└── labels/{train,val,test}/
```

Every image needs a same-named `.txt` label file in the matching `labels/`
subfolder, e.g.:

```
images/train/battery_001.jpg
labels/train/battery_001.txt
```

## Label format (YOLO)

Each line in a label file is one object:

```
<class_id> <x_center> <y_center> <width> <height>
```

All four numeric values are normalized to `0.0–1.0` relative to image
width/height. Example:

```
0 0.512 0.486 0.320 0.650
```

## Classes (must match backend/config.py exactly)

| id | name        |
|----|-------------|
| 0  | battery     |
| 1  | pcb         |
| 2  | copper_wire |
| 3  | ram         |
| 4  | hard_disk   |
| 5  | connector   |
| 6  | capacitor   |
| 7  | ic          |
| 8  | speaker     |
| 9  | display     |

## Target volume

~300 images per class → ~3,000 images total, split roughly:

- 70% train
- 20% validation
- 10% test

## Where to get real images

You are responsible for sourcing/capturing real, appropriately-licensed
images. Options:

1. **Capture your own** — photograph real e-waste components (recommended
   for an SIH/hackathon project; also gives you full annotation control).
2. **Public datasets** — search for existing open e-waste / PCB / electronic
   component datasets (e.g. on Roboflow Universe, Kaggle) and check their
   license permits your use case before downloading.
3. **Combine sources** — mix your own captures with a public dataset to hit
   volume targets, then re-run `training/dataset_check.py` to catch
   duplicates and validate labels across the merged set.

## Quality guidelines

Include variation across:
- camera angles, lighting, indoor/outdoor
- clean / dirty / damaged / partially hidden components
- multiple components per image
- different backgrounds and component sizes
- low-light shots

Avoid near-duplicate images across train/val/test splits (train/test
leakage) — `training/dataset_check.py` will flag likely duplicates by file
hash, but similar-but-not-identical near-duplicates need a manual pass.

## Validating your dataset

Once you've added images and labels:

```powershell
python training/dataset_check.py
```

This reports: missing images/labels, invalid class ids, malformed lines,
empty annotation files, class distribution, and potential duplicate files.
