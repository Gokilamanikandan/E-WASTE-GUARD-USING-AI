"""
Model loading + inference service.

Responsibilities:
  * Look for the trained custom model at models/e_waste_yolo.pt.
  * If present -> load it, mode = "custom".
  * If absent  -> fall back to a generic pretrained YOLO for demo purposes
    ONLY, mode = "demo", and the API/frontend must clearly disclose this.
    Generic-model output must never be presented as accurate e-waste
    detection.
"""
import logging
import time
from dataclasses import dataclass
from typing import List, Tuple

import numpy as np

from backend import config

logger = logging.getLogger("ewasteguard.model_service")

DEMO_MODE_NOTICE = "Custom e-waste model not installed — demo detection only."


@dataclass
class RawDetection:
    class_id: int
    class_name: str
    confidence: float
    box: Tuple[float, float, float, float]  # x1, y1, x2, y2


class ModelService:
    """Singleton-style wrapper around an Ultralytics YOLO model."""

    def __init__(self) -> None:
        self._model = None
        self._mode = "unloaded"  # "custom" | "demo" | "unloaded"
        self._load()

    def _load(self) -> None:
        try:
            from ultralytics import YOLO
        except ImportError:
            logger.error("ultralytics is not installed; detection will be unavailable.")
            self._model = None
            self._mode = "unavailable"
            return

        if config.CUSTOM_MODEL_PATH.exists():
            logger.info("Loading custom e-waste model from %s", config.CUSTOM_MODEL_PATH)
            self._model = YOLO(str(config.CUSTOM_MODEL_PATH))
            self._mode = "custom"
        else:
            logger.warning(
                "%s not found. Falling back to a generic pretrained YOLO model "
                "for DEMO PURPOSES ONLY. %s",
                config.CUSTOM_MODEL_PATH, DEMO_MODE_NOTICE,
            )
            # A generic COCO-pretrained checkpoint, used only to keep the demo
            # pipeline runnable end-to-end before a custom model exists.
            # Ultralytics will auto-download this small checkpoint on first use.
            self._model = YOLO("yolov8n.pt")
            self._mode = "demo"

    @property
    def mode(self) -> str:
        return self._mode

    @property
    def demo_mode(self) -> bool:
        return self._mode != "custom"

    def status(self) -> dict:
        return {
            "model": "custom" if self._mode == "custom" else "generic",
            "demo_mode": self.demo_mode,
            "notice": DEMO_MODE_NOTICE if self.demo_mode else None,
        }

    def predict(self, image_bgr: np.ndarray) -> Tuple[List[RawDetection], float]:
        """
        Run inference on a BGR numpy image (as decoded by OpenCV).
        Returns (detections, processing_time_seconds).
        """
        if self._model is None:
            return [], 0.0

        start = time.perf_counter()
        results = self._model.predict(
            source=image_bgr,
            conf=config.YOLO_INFERENCE_CONF,
            verbose=False,
        )
        elapsed = time.perf_counter() - start

        detections: List[RawDetection] = []
        if not results:
            return detections, elapsed

        result = results[0]
        names = result.names  # class_id -> name, from the loaded model itself

        for box in result.boxes:
            cls_id = int(box.cls.item())
            conf = float(box.conf.item())
            xyxy = box.xyxy[0].tolist()

            if self._mode == "custom":
                # Custom model: trust config.CLASS_NAMES as the canonical mapping
                # (it should match dataset/data.yaml exactly).
                class_name = config.CLASS_NAMES.get(cls_id, names.get(cls_id, f"class_{cls_id}"))
            else:
                # Demo/generic model: labels come from COCO and are NOT e-waste
                # classes. Prefix clearly so the API/UI never implies these are
                # real e-waste predictions.
                raw_name = names.get(cls_id, f"class_{cls_id}")
                class_name = f"unrecognized_object:{raw_name}"

            detections.append(
                RawDetection(
                    class_id=cls_id,
                    class_name=class_name,
                    confidence=conf,
                    box=(xyxy[0], xyxy[1], xyxy[2], xyxy[3]),
                )
            )

        return detections, elapsed


# Module-level singleton, created once at import time and reused by the API.
model_service = ModelService()
