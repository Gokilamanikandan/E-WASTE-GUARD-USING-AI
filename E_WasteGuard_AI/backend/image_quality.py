"""
Pre-detection image quality checks: blur, brightness, resolution, validity.

Runs BEFORE the YOLO model so we never present a confident answer from an
image that is too dark, too blurry, or too small to trust.
"""
from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np

from backend import config


@dataclass
class QualityResult:
    ok: bool
    message: Optional[str]
    blur_score: Optional[float] = None
    brightness: Optional[float] = None
    width: Optional[int] = None
    height: Optional[int] = None


def _laplacian_variance(gray: np.ndarray) -> float:
    """Higher variance = sharper image. Standard blur-detection heuristic."""
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def _mean_brightness(gray: np.ndarray) -> float:
    return float(np.mean(gray))


def check_image_quality(image_bytes: bytes) -> QualityResult:
    """
    Decode raw image bytes and run quality checks.

    Returns a QualityResult; ok=False means the caller should reject the
    image with QualityResult.message rather than running detection on it.
    """
    np_arr = np.frombuffer(image_bytes, dtype=np.uint8)
    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    if img is None or img.size == 0:
        return QualityResult(ok=False, message="The uploaded file is not a valid or readable image.")

    height, width = img.shape[:2]

    if width < config.MIN_RESOLUTION_WIDTH or height < config.MIN_RESOLUTION_HEIGHT:
        return QualityResult(
            ok=False,
            message=(
                f"Image resolution is too low ({width}x{height}). "
                f"Please upload an image at least {config.MIN_RESOLUTION_WIDTH}x"
                f"{config.MIN_RESOLUTION_HEIGHT}."
            ),
            width=width, height=height,
        )

    if max(width, height) > config.MAX_IMAGE_DIMENSION:
        return QualityResult(
            ok=False,
            message=f"Image dimensions exceed the maximum allowed ({config.MAX_IMAGE_DIMENSION}px).",
            width=width, height=height,
        )

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur_score = _laplacian_variance(gray)
    brightness = _mean_brightness(gray)

    if blur_score < config.BLUR_LAPLACIAN_THRESHOLD:
        return QualityResult(
            ok=False,
            message="Image quality is insufficient (too blurry). Please upload a clearer image.",
            blur_score=blur_score, brightness=brightness, width=width, height=height,
        )

    if brightness < config.MIN_BRIGHTNESS:
        return QualityResult(
            ok=False,
            message="Image quality is insufficient (too dark). Please upload a photo with better lighting.",
            blur_score=blur_score, brightness=brightness, width=width, height=height,
        )

    if brightness > config.MAX_BRIGHTNESS:
        return QualityResult(
            ok=False,
            message="Image quality is insufficient (overexposed/too bright). Please retake the photo.",
            blur_score=blur_score, brightness=brightness, width=width, height=height,
        )

    return QualityResult(ok=True, message=None, blur_score=blur_score, brightness=brightness,
                          width=width, height=height)
