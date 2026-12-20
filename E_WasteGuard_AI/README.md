# E-WasteGuard AI

**AI-Based E-Waste Component Identification, Safety and Recovery Assistant**

An AI-powered computer-vision system that identifies reusable, recyclable,
and hazardous components inside electronic waste from a single image —
built to help informal e-waste recyclers and workers handle components more
safely, with a clean web UI and a FastAPI backend.

> ⚠️ This system does **not** guarantee safety and does **not** provide
> exact market prices. All risk levels and recovery values are AI-assisted
> / indicative guidance only.

---

## Table of contents

1. [Architecture](#architecture)
2. [Project structure](#project-structure)
3. [Installation (Windows / VS Code)](#installation-windows--vs-code)
4. [Running the backend](#running-the-backend)
5. [Dataset preparation](#dataset-preparation)
6. [Training the model](#training-the-model)
7. [Validation](#validation)
8. [Prediction](#prediction)
9. [Installing the trained model](#installing-the-trained-model)
10. [API documentation](#api-documentation)
11. [Testing](#testing)
12. [Troubleshooting](#troubleshooting)
13. [Real-world testing checklist](#real-world-testing-checklist)
14. [Innovation highlights](#innovation-highlights)
15. [Accuracy & evaluation methodology](#accuracy--evaluation-methodology)
16. [Future enhancements](#future-enhancements)

---

## Architecture

```
Image ─▶ Quality Check ─▶ YOLO Detection ─▶ Rules Engine ─▶ FastAPI ─▶ DB
                                                                │
                                                                ▼
                                                        Web Frontend
```

See `docs/PROJECT_PLAN.md` for the full architecture explanation and
`docs/API.md` for API details.

## Project structure

```
E_WasteGuard_AI/
├── backend/            # FastAPI app, DB models, rules engine, model service
├── frontend/            # HTML/CSS/JS web UI
├── dataset/             # YOLO dataset structure + data.yaml (bring your own images)
├── training/            # train / validate / predict / dataset_check scripts
├── models/              # place e_waste_yolo.pt here after training
├── uploads/             # runtime-uploaded images
├── docs/                # project plan, API docs, training guide
├── tests/               # pytest test suite
├── requirements.txt
├── .env.example
├── Dockerfile / docker-compose.yml
├── run.py
└── README.md
```

---

## Installation (Windows / VS Code)

Requires **Python 3.11 or 3.12**.

```powershell
python --version
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

(Optional) copy the environment template:
```powershell
copy .env.example .env
```

---

## Running the backend

```powershell
python run.py
```

Open the app: **http://127.0.0.1:8000**
Swagger API docs: **http://127.0.0.1:8000/docs**

On first run, if `models/e_waste_yolo.pt` does not exist yet, the app
starts in **demo mode** — the pipeline works end-to-end, but the UI/API
clearly show "Custom e-waste model not installed — demo detection only."

---

## Dataset preparation

See **`dataset/README.md`** for full details. Summary:

1. Collect/capture real e-waste images (target ~300 per class × 10 classes
   ≈ 3,000 images). This repository does **not** include a fabricated
   dataset — you must source real, appropriately licensed images.
2. Annotate in YOLO format (`class_id x_center y_center width height`,
   normalized 0–1).
3. If you have a flat folder of raw pairs, split it:
   ```powershell
   python training/split_dataset.py --source raw_data --dest dataset --train 0.7 --val 0.2 --test 0.1
   ```
4. Validate the dataset:
   ```powershell
   python training/dataset_check.py
   ```

## Training the model

```powershell
python training/train.py --epochs 100 --imgsz 640
```

Full options in `docs/MODEL_TRAINING.md`. CPU is used automatically if no
CUDA GPU is available.

## Validation

```powershell
python training/validate.py --weights runs/e_waste/weights/best.pt --split test
```

Reports real Precision / Recall / mAP@50 / mAP@50-95 / per-class metrics —
never fabricated. See `docs/MODEL_TRAINING.md` for metric definitions.

## Prediction

```powershell
python training/predict.py --weights runs/e_waste/weights/best.pt --source test.jpg
```

## Installing the trained model

```powershell
copy runs\e_waste\weights\best.pt models\e_waste_yolo.pt
python run.py
```

---

## API documentation

Full reference in `docs/API.md`. Quick summary:

| Method | Path           | Purpose                        |
|--------|----------------|---------------------------------|
| GET    | `/api/health`  | Backend + model status          |
| POST   | `/api/scan`    | Upload an image, get detections |
| GET    | `/api/history` | Recent scan history              |
| GET    | `/api/stats`   | Dashboard aggregate statistics  |

---

## Testing

```powershell
pytest tests/ -v
```

Covers:
- Backend: health, invalid upload, valid upload, low-quality image
  rejection, history persistence.
- Dataset: missing labels, invalid class ids, malformed lines, empty
  annotations, duplicate detection.
- Image quality: blur, brightness, resolution, invalid-file handling.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `requirements.txt not found` | Make sure you're running pip from the project root: `cd E_WasteGuard_AI` first. |
| Wrong Python version | Install Python 3.11/3.12 from python.org and recreate the venv. |
| `pip install` errors | Upgrade pip first: `python -m pip install --upgrade pip`, then retry. |
| Ultralytics install fails | Ensure you have a recent pip and enough disk space; try `pip install ultralytics --no-cache-dir`. |
| CUDA unavailable | Not required — training/inference automatically fall back to CPU (`device=auto`). |
| `port 8000 already in use` | Run `python run.py --port 8080` and open that port instead. |
| Missing model | Expected before training — app runs in demo mode. See `models/README.md`. |
| Invalid dataset path | Run scripts from the project root, or pass an absolute `--data`/`--dataset-dir` path. |
| Missing label files | Run `python training/dataset_check.py` to list exactly which files are missing. |
| Incorrect `data.yaml` | Compare against `dataset/data.yaml` — class ids/names must match `backend/config.py` exactly. |
| Frontend can't reach backend | Confirm `python run.py` is running and you're opening `http://127.0.0.1:8000` (not opening `index.html` directly from disk). |

---

## Real-world testing checklist

```
□ Laptop motherboard      □ Connector
□ Mobile phone PCB        □ Capacitor
□ Battery                 □ IC
□ RAM                     □ Speaker
□ Hard disk               □ Display
□ Copper wire             □ Multiple components in one image
□ Damaged component       □ Low-light image
□ Blurred image           □ Unknown object
```

---

## Innovation highlights

1. **Single-image multi-component e-waste detection** — one photo, every
   visible component identified at once.
2. **AI-assisted safety risk analysis** — transparent, auditable rule
   engine (not an opaque LLM judgment call).
3. **Reusable / recyclable / hazardous recovery intelligence** — actionable
   categorization per component.
4. **Indicative recovery-value estimation** — helps prioritize handling
   without claiming exact market prices.
5. **Confidence-aware detection + image-quality gating** — never presents
   a confident answer from a bad photo or a low-confidence detection.

## Accuracy & evaluation methodology

Model quality is measured only via `training/validate.py` against a
held-out test split, reporting Precision, Recall, mAP@50, and mAP@50-95 —
see `docs/MODEL_TRAINING.md` for exact definitions and the improvement loop
to run if results are weak (more data → fix annotations → balance classes
→ add hard examples → retrain → re-evaluate).

## Future enhancements

- Integrate a verified scrap-metal/e-waste pricing API for real pricing
  instead of indicative ranges.
- Multi-language frontend (Hindi, Tamil, etc.) for informal-sector workers.
- Offline/edge inference for low-connectivity recycling sites.
- Expand class list (e.g., transformers, switches, sensors) as more data
  is collected.
- Mobile app wrapper around the existing FastAPI backend.
