# API Documentation — E-WasteGuard AI

Base URL (local dev): `http://127.0.0.1:8000`
Interactive Swagger UI: `http://127.0.0.1:8000/docs`

All responses are JSON.

---

## GET /api/health

Returns backend and model status.

**Response**
```json
{
  "status": "ok",
  "model_mode": "custom",
  "demo_mode": false,
  "version": "1.0.0"
}
```

---

## POST /api/scan

Upload an image for analysis.

**Request:** `multipart/form-data`, field name `file` (image/jpeg, image/png, image/webp, image/bmp; ≤10MB).

**Response (quality OK):**
```json
{
  "id": 12,
  "timestamp": "2026-09-10T10:15:00Z",
  "image_name": "a1b2c3d4.jpg",
  "image_quality_ok": true,
  "image_quality_message": null,
  "model_mode": "custom",
  "demo_mode_notice": null,
  "detections": [
    {
      "component": "battery",
      "confidence": 0.91,
      "confidence_band": "confirmed",
      "bounding_box": {"x1": 10.2, "y1": 5.0, "x2": 100.4, "y2": 200.7},
      "category": "Hazardous",
      "risk_level": "High",
      "safety_guidance": "Treat as hazardous...",
      "recovery_action": "Route to certified hazardous e-waste collector...",
      "estimated_value_min": 5,
      "estimated_value_max": 40,
      "currency": "INR"
    }
  ],
  "overall_risk_level": "High",
  "overall_recovery_category": "Hazardous",
  "estimated_total_value_min": 5,
  "estimated_total_value_max": 40,
  "processing_time": 0.183,
  "disclaimer": "AI-assisted result. Risk levels and recovery values are indicative guidance only, not a safety guarantee or exact market price."
}
```

**Response (quality rejected):**
```json
{
  "id": -1,
  "image_quality_ok": false,
  "image_quality_message": "Image quality is insufficient (too blurry). Please upload a clearer image.",
  "detections": [],
  "...": "..."
}
```

---

## GET /api/history?limit=50

Returns recent scans, most recent first.

```json
[
  {
    "id": 12,
    "timestamp": "2026-09-10T10:15:00Z",
    "image_name": "a1b2c3d4.jpg",
    "confidence": 0.91,
    "risk_level": "High",
    "recovery_category": "Hazardous",
    "estimated_value": 22.5,
    "processing_time": 0.183,
    "model_mode": "custom"
  }
]
```

---

## GET /api/stats

Aggregate dashboard statistics.

```json
{
  "total_scans": 40,
  "components_detected": 87,
  "hazardous_components": 12,
  "reusable_components": 35,
  "recyclable_components": 30,
  "needs_review_components": 10,
  "model_mode": "custom"
}
```
