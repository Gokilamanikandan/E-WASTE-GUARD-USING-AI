"""
Central configuration for E-WasteGuard AI backend.

Every tunable value (paths, thresholds, limits) lives here so the rest of
the codebase never hard-codes a magic number. Values can be overridden with
environment variables (see .env.example).
"""
import os
from pathlib import Path

# ---------------------------------------------------------------------------
# Base paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent  # project root

MODELS_DIR = BASE_DIR / "models"
CUSTOM_MODEL_PATH = Path(os.getenv("EWG_MODEL_PATH", MODELS_DIR / "e_waste_yolo.pt"))

UPLOADS_DIR = Path(os.getenv("EWG_UPLOADS_DIR", BASE_DIR / "uploads"))
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_URL = os.getenv("EWG_DATABASE_URL", f"sqlite:///{BASE_DIR / 'ewasteguard.db'}")

# ---------------------------------------------------------------------------
# Class map — single source of truth for all 10 detection classes.
# YOLO training (data.yaml), backend, frontend and reports must all match
# this mapping. Never rename/reorder without updating dataset/data.yaml too.
# ---------------------------------------------------------------------------
CLASS_NAMES = {
    0: "battery",
    1: "pcb",
    2: "copper_wire",
    3: "ram",
    4: "hard_disk",
    5: "connector",
    6: "capacitor",
    7: "ic",
    8: "speaker",
    9: "display",
}
NUM_CLASSES = len(CLASS_NAMES)

# ---------------------------------------------------------------------------
# Confidence thresholds (configurable, NOT claims of real-world probability)
# ---------------------------------------------------------------------------
CONF_CONFIRMED = float(os.getenv("EWG_CONF_CONFIRMED", 0.80))
CONF_POSSIBLE = float(os.getenv("EWG_CONF_POSSIBLE", 0.50))
# below CONF_POSSIBLE -> "low confidence, request better image"

YOLO_INFERENCE_CONF = float(os.getenv("EWG_YOLO_INFERENCE_CONF", 0.25))  # raw model conf floor

# ---------------------------------------------------------------------------
# Image quality thresholds
# ---------------------------------------------------------------------------
MIN_RESOLUTION_WIDTH = int(os.getenv("EWG_MIN_WIDTH", 200))
MIN_RESOLUTION_HEIGHT = int(os.getenv("EWG_MIN_HEIGHT", 200))
BLUR_LAPLACIAN_THRESHOLD = float(os.getenv("EWG_BLUR_THRESHOLD", 60.0))
MIN_BRIGHTNESS = float(os.getenv("EWG_MIN_BRIGHTNESS", 25.0))
MAX_BRIGHTNESS = float(os.getenv("EWG_MAX_BRIGHTNESS", 230.0))

# ---------------------------------------------------------------------------
# Upload / security limits
# ---------------------------------------------------------------------------
MAX_UPLOAD_SIZE_MB = int(os.getenv("EWG_MAX_UPLOAD_MB", 10))
MAX_UPLOAD_SIZE_BYTES = MAX_UPLOAD_SIZE_MB * 1024 * 1024
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/webp", "image/bmp"}
MAX_IMAGE_DIMENSION = int(os.getenv("EWG_MAX_IMAGE_DIMENSION", 4096))

# ---------------------------------------------------------------------------
# CORS
# ---------------------------------------------------------------------------
CORS_ALLOW_ORIGINS = os.getenv("EWG_CORS_ORIGINS", "*").split(",")

# ---------------------------------------------------------------------------
# App metadata
# ---------------------------------------------------------------------------
APP_NAME = "E-WasteGuard AI"
APP_VERSION = "1.0.0"
