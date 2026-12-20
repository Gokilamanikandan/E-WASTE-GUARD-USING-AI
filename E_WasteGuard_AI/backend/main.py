"""
E-WasteGuard AI — FastAPI backend entry point.

Endpoints:
    GET  /api/health
    GET  /api/stats
    GET  /api/history
    POST /api/scan

Also serves the static frontend (frontend/) at "/" and mounts uploaded
images (read-only) so history thumbnails could be shown if desired.
"""
import logging
import time
import uuid
from pathlib import Path
from typing import List

import cv2
import numpy as np
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from backend import config, schemas
from backend.database import init_db, get_db, ScanRecord
from backend.image_quality import check_image_quality
from backend.model_service import model_service
from backend.rules import get_rule, worst_risk, dominant_category

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ewasteguard.main")

app = FastAPI(
    title=config.APP_NAME,
    version=config.APP_VERSION,
    description=(
        "AI-based e-waste component identification, safety and recovery "
        "assistant. Risk levels and recovery values are AI-assisted / "
        "indicative guidance only."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ALLOW_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    init_db()
    logger.info("Model service mode: %s", model_service.mode)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _confidence_band(conf: float) -> str:
    if conf >= config.CONF_CONFIRMED:
        return "confirmed"
    if conf >= config.CONF_POSSIBLE:
        return "possible"
    return "low_confidence"


def _safe_filename(original_name: str) -> str:
    """Never trust the client-supplied filename; generate a safe unique one."""
    ext = Path(original_name).suffix.lower()
    if ext not in config.ALLOWED_EXTENSIONS:
        ext = ".jpg"
    return f"{uuid.uuid4().hex}{ext}"


def _validate_upload(file: UploadFile, raw_bytes: bytes) -> None:
    ext = Path(file.filename or "").suffix.lower()
    if ext not in config.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed: {sorted(config.ALLOWED_EXTENSIONS)}",
        )
    if file.content_type not in config.ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported MIME type '{file.content_type}'.",
        )
    if len(raw_bytes) > config.MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds the maximum allowed size of {config.MAX_UPLOAD_SIZE_MB}MB.",
        )
    if len(raw_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/api/health", response_model=schemas.HealthResponse, tags=["system"])
def health():
    status = model_service.status()
    return schemas.HealthResponse(
        status="ok" if model_service.mode != "unavailable" else "degraded",
        model_mode=status["model"],
        demo_mode=status["demo_mode"],
        version=config.APP_VERSION,
    )


@app.post("/api/scan", response_model=schemas.ScanResponse, tags=["scan"])
async def scan_image(file: UploadFile = File(...), db: Session = Depends(get_db)):
    raw_bytes = await file.read()
    _validate_upload(file, raw_bytes)

    quality = check_image_quality(raw_bytes)
    if not quality.ok:
        # Return 200 with image_quality_ok=False rather than a hard error,
        # so the frontend can show a friendly "retake photo" message using
        # the same response shape.
        return schemas.ScanResponse(
            id=-1,
            timestamp=__import__("datetime").datetime.now(__import__("datetime").timezone.utc),
            image_name=file.filename or "unknown",
            image_quality_ok=False,
            image_quality_message=quality.message,
            model_mode=model_service.status()["model"],
            demo_mode_notice=model_service.status()["notice"],
            detections=[],
            overall_risk_level="None",
            overall_recovery_category="Needs Review",
            processing_time=0.0,
        )

    np_arr = np.frombuffer(raw_bytes, dtype=np.uint8)
    image_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    raw_detections, processing_time = model_service.predict(image_bgr)

    detections: List[schemas.DetectionResult] = []
    risk_levels = []
    categories = []
    total_min = 0.0
    total_max = 0.0
    highest_conf = 0.0

    for det in raw_detections:
        band = _confidence_band(det.confidence)
        highest_conf = max(highest_conf, det.confidence)

        if band == "low_confidence":
            # Still surface it, but flagged for manual review, never as a
            # confident hazardous/recyclable claim.
            category = "Needs Review"
            risk_level = "Medium"
            guidance = "Low confidence detection — please retake a clearer photo or have this reviewed manually."
            action = "Manual review required."
            v_min = v_max = None
        else:
            rule = get_rule(det.class_name)
            category = rule.category
            risk_level = rule.risk_level
            guidance = rule.safety_guidance
            action = rule.recovery_action
            v_min, v_max = rule.value_min, rule.value_max
            total_min += v_min
            total_max += v_max

        risk_levels.append(risk_level)
        categories.append(category)

        detections.append(
            schemas.DetectionResult(
                component=det.class_name,
                confidence=round(det.confidence, 4),
                confidence_band=band,
                bounding_box=schemas.BoundingBox(
                    x1=det.box[0], y1=det.box[1], x2=det.box[2], y2=det.box[3]
                ),
                category=category,
                risk_level=risk_level,
                safety_guidance=guidance,
                recovery_action=action,
                estimated_value_min=v_min,
                estimated_value_max=v_max,
            )
        )

    overall_risk = worst_risk(risk_levels)
    overall_category = dominant_category(categories)

    safe_name = _safe_filename(file.filename or "upload.jpg")
    dest_path = config.UPLOADS_DIR / safe_name
    with open(dest_path, "wb") as f:
        f.write(raw_bytes)

    record = ScanRecord(
        image_name=safe_name,
        detected_components=[d.dict() for d in detections],
        confidence=highest_conf,
        risk_level=overall_risk,
        recovery_category=overall_category,
        estimated_value=(total_min + total_max) / 2 if detections else None,
        processing_time=processing_time,
        model_mode=model_service.status()["model"],
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return schemas.ScanResponse(
        id=record.id,
        timestamp=record.timestamp,
        image_name=safe_name,
        image_quality_ok=True,
        image_quality_message=None,
        model_mode=model_service.status()["model"],
        demo_mode_notice=model_service.status()["notice"],
        detections=detections,
        overall_risk_level=overall_risk,
        overall_recovery_category=overall_category,
        estimated_total_value_min=total_min if detections else None,
        estimated_total_value_max=total_max if detections else None,
        processing_time=round(processing_time, 4),
    )


@app.get("/api/history", response_model=List[schemas.ScanHistoryItem], tags=["scan"])
def get_history(limit: int = Query(50, ge=1, le=500), db: Session = Depends(get_db)):
    rows = (
        db.query(ScanRecord)
        .order_by(ScanRecord.timestamp.desc())
        .limit(limit)
        .all()
    )
    return [
        schemas.ScanHistoryItem(
            id=r.id, timestamp=r.timestamp, image_name=r.image_name,
            confidence=r.confidence, risk_level=r.risk_level,
            recovery_category=r.recovery_category, estimated_value=r.estimated_value,
            processing_time=r.processing_time, model_mode=r.model_mode,
        )
        for r in rows
    ]


@app.get("/api/stats", response_model=schemas.StatsResponse, tags=["scan"])
def get_stats(db: Session = Depends(get_db)):
    rows = db.query(ScanRecord).all()

    components_detected = 0
    hazardous = reusable = recyclable = needs_review = 0

    for r in rows:
        for comp in (r.detected_components or []):
            components_detected += 1
            cat = comp.get("category")
            if cat == "Hazardous":
                hazardous += 1
            elif cat == "Reusable":
                reusable += 1
            elif cat == "Recyclable":
                recyclable += 1
            else:
                needs_review += 1

    return schemas.StatsResponse(
        total_scans=len(rows),
        components_detected=components_detected,
        hazardous_components=hazardous,
        reusable_components=reusable,
        recyclable_components=recyclable,
        needs_review_components=needs_review,
        model_mode=model_service.status()["model"],
    )


# ---------------------------------------------------------------------------
# Static frontend
# ---------------------------------------------------------------------------
FRONTEND_DIR = config.BASE_DIR / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
