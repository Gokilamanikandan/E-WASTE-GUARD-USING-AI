"""
Backend API tests (pytest + FastAPI TestClient).

Run with:
    pytest tests/test_backend_api.py -v

Notes:
  * These tests exercise the API contract (status codes, response shape),
    the image-quality gate, and DB persistence. They do NOT assert specific
    e-waste class predictions, since in demo mode (no models/e_waste_yolo.pt)
    the generic fallback model won't recognize e-waste classes at all —
    that's expected and is exactly what image_quality_ok / demo_mode_notice
    exist to make visible to the user.
  * A tiny synthetic image is generated in-memory rather than bundling a
    real e-waste photo the assistant cannot legitimately produce.
"""
import io

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from backend.main import app

client = TestClient(app)


def _make_image_bytes(width=400, height=400, color=(120, 120, 120), noisy=True) -> bytes:
    """Build a synthetic in-memory JPEG for upload tests."""
    arr = np.full((height, width, 3), color, dtype=np.uint8)
    if noisy:
        # add some texture so it doesn't get flagged as artificially blurry/flat
        rng = np.random.default_rng(0)
        noise = rng.integers(0, 60, size=arr.shape, dtype=np.uint8)
        arr = np.clip(arr.astype(int) + noise, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr, mode="RGB")
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return buf.getvalue()


def test_health_endpoint():
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] in ("ok", "degraded")
    assert "model_mode" in body
    assert "demo_mode" in body


def test_stats_endpoint_shape():
    res = client.get("/api/stats")
    assert res.status_code == 200
    body = res.json()
    for key in [
        "total_scans", "components_detected", "hazardous_components",
        "reusable_components", "recyclable_components", "needs_review_components",
    ]:
        assert key in body


def test_history_endpoint_shape():
    res = client.get("/api/history?limit=5")
    assert res.status_code == 200
    assert isinstance(res.json(), list)


def test_scan_rejects_unsupported_file_type():
    res = client.post(
        "/api/scan",
        files={"file": ("note.txt", b"not an image", "text/plain")},
    )
    assert res.status_code == 400


def test_scan_rejects_empty_file():
    res = client.post(
        "/api/scan",
        files={"file": ("empty.jpg", b"", "image/jpeg")},
    )
    assert res.status_code == 400


def test_scan_flags_low_quality_dark_image():
    dark_bytes = _make_image_bytes(color=(2, 2, 2), noisy=False)
    res = client.post(
        "/api/scan",
        files={"file": ("dark.jpg", dark_bytes, "image/jpeg")},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["image_quality_ok"] is False
    assert body["image_quality_message"]


def test_scan_accepts_valid_image_and_returns_expected_shape():
    good_bytes = _make_image_bytes()
    res = client.post(
        "/api/scan",
        files={"file": ("sample.jpg", good_bytes, "image/jpeg")},
    )
    assert res.status_code == 200
    body = res.json()
    assert "detections" in body
    assert "overall_risk_level" in body
    assert "processing_time" in body
    assert body["disclaimer"]


def test_scan_persists_to_history():
    before = client.get("/api/stats").json()["total_scans"]
    good_bytes = _make_image_bytes()
    scan_res = client.post(
        "/api/scan",
        files={"file": ("sample2.jpg", good_bytes, "image/jpeg")},
    )
    assert scan_res.status_code == 200
    if scan_res.json()["image_quality_ok"]:
        after = client.get("/api/stats").json()["total_scans"]
        assert after == before + 1
