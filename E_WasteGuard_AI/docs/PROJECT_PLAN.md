# E-WasteGuard AI — Project Plan

## 1. Problem
Informal e-waste recyclers often lack the training to identify which
components in a pile of electronic scrap are safely reusable, recyclable,
or hazardous — leading to unsafe handling and lost recoverable value.

## 2. Solution
A computer-vision pipeline that takes a single photo of e-waste, detects
individual components with a custom-trained YOLO model, and layers on a
transparent, rule-based engine to classify each detection by safety risk
and recovery category, plus an indicative recovery value.

## 3. System Architecture

```
                ┌──────────────┐
   Image  ───▶  │ Image Quality │──▶ reject if too blurry/dark/small
                │    Check      │
                └───────┬───────┘
                        │ ok
                        ▼
                ┌──────────────┐
                │  YOLO Model   │  (custom e_waste_yolo.pt, or demo fallback)
                │  Detection    │
                └───────┬───────┘
                        │ raw detections (class, conf, box)
                        ▼
                ┌──────────────┐
                │  Rules Engine │  risk / category / value  (backend/rules.py)
                └───────┬───────┘
                        │
                        ▼
                ┌──────────────┐        ┌───────────────┐
                │  FastAPI API  │──────▶ │  SQLite/Postgres│ (scan history)
                └───────┬───────┘        └───────────────┘
                        │ JSON
                        ▼
                ┌──────────────┐
                │  Web Frontend │  dashboard, upload, results, history
                └──────────────┘
```

## 4. Why a rule-based safety engine (not an LLM)?
Safety classification must be auditable, reproducible, and impossible to
"hallucinate." A hard-coded lookup table (`backend/rules.py`) means every
risk level and safety instruction can be reviewed, versioned, and edited
by a domain expert without touching the AI model.

## 5. Confidence handling
Detections are bucketed into confirmed / possible / low-confidence bands
using configurable thresholds. Low-confidence detections are never given a
firm safety/recovery classification — they're flagged "Needs Review"
instead, and users are asked to retake the photo.

## 6. Roadmap
- Phase 1: Pipeline + demo-mode end-to-end (this deliverable).
- Phase 2: Collect/label a real dataset (~3,000 images, 10 classes).
- Phase 3: Train + validate custom YOLO model; install as `models/e_waste_yolo.pt`.
- Phase 4: Field test with real e-waste scrap; iterate on classes/dataset.
- Phase 5 (future): pricing API integration, multi-language UI, mobile app,
  offline inference for low-connectivity recycling sites.
