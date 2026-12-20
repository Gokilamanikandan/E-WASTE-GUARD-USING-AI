"""
Image quality check tests.

Run with:
    pytest tests/test_image_quality.py -v
"""
import io

import numpy as np
from PIL import Image

from backend.image_quality import check_image_quality


def _to_jpeg_bytes(arr: np.ndarray) -> bytes:
    img = Image.fromarray(arr, mode="RGB")
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return buf.getvalue()


def test_rejects_invalid_bytes():
    result = check_image_quality(b"this is not an image")
    assert result.ok is False
    assert "valid" in result.message.lower() or "readable" in result.message.lower()


def test_rejects_too_small_image():
    arr = np.random.randint(0, 255, (50, 50, 3), dtype=np.uint8)
    result = check_image_quality(_to_jpeg_bytes(arr))
    assert result.ok is False
    assert "resolution" in result.message.lower()


def test_rejects_too_dark_image():
    arr = np.full((300, 300, 3), 2, dtype=np.uint8)
    result = check_image_quality(_to_jpeg_bytes(arr))
    assert result.ok is False
    assert "dark" in result.message.lower() or "blurry" in result.message.lower()


def test_rejects_flat_blurry_image():
    # Uniform color = zero Laplacian variance = "blurry" by this heuristic
    arr = np.full((300, 300, 3), 128, dtype=np.uint8)
    result = check_image_quality(_to_jpeg_bytes(arr))
    assert result.ok is False


def test_accepts_reasonable_image():
    rng = np.random.default_rng(1)
    arr = rng.integers(60, 200, size=(300, 300, 3), dtype=np.uint8)
    result = check_image_quality(_to_jpeg_bytes(arr))
    assert result.ok is True
    assert result.width == 300 and result.height == 300
