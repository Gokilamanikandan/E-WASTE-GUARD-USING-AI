"""Pydantic schemas (request/response models) for the FastAPI API."""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class BoundingBox(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float


class DetectionResult(BaseModel):
    component: str
    confidence: float
    confidence_band: str  # "confirmed" | "possible" | "low_confidence"
    bounding_box: BoundingBox
    category: str  # Reusable | Recyclable | Hazardous | Needs Review
    risk_level: str  # None | Low | Medium | High | Critical
    safety_guidance: str
    recovery_action: str
    estimated_value_min: Optional[float] = None
    estimated_value_max: Optional[float] = None
    currency: str = "INR"


class ScanResponse(BaseModel):
    id: int
    timestamp: datetime
    image_name: str
    image_quality_ok: bool
    image_quality_message: Optional[str] = None
    model_mode: str  # "custom" | "demo"
    demo_mode_notice: Optional[str] = None
    detections: List[DetectionResult]
    overall_risk_level: str
    overall_recovery_category: str
    estimated_total_value_min: Optional[float] = None
    estimated_total_value_max: Optional[float] = None
    processing_time: float
    disclaimer: str = Field(
        default=(
            "AI-assisted result. Risk levels and recovery values are indicative "
            "guidance only, not a safety guarantee or exact market price."
        )
    )


class ScanHistoryItem(BaseModel):
    id: int
    timestamp: datetime
    image_name: str
    confidence: float
    risk_level: str
    recovery_category: str
    estimated_value: Optional[float]
    processing_time: float
    model_mode: str


class StatsResponse(BaseModel):
    total_scans: int
    components_detected: int
    hazardous_components: int
    reusable_components: int
    recyclable_components: int
    needs_review_components: int
    model_mode: str


class HealthResponse(BaseModel):
    status: str
    model_mode: str
    demo_mode: bool
    version: str
