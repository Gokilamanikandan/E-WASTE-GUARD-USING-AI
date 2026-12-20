#!/usr/bin/env python3
"""
validate.py — evaluate a trained E-WasteGuard YOLO model on the test/val set.

Reports real metrics computed by Ultralytics against your dataset:
    Precision, Recall, mAP@50, mAP@50-95, per-class breakdown.

These are NOT fabricated. If you haven't trained on real data yet, this
script has nothing meaningful to evaluate — train first.

IMPORTANT — metric definitions (do not confuse these):
  - Classification accuracy: fraction of predictions exactly correct.
    Not directly reported for detection tasks with multiple objects/boxes.
  - Precision: of all predicted boxes for a class, what fraction were correct
    (few false positives = high precision).
  - Recall: of all actual objects of a class, what fraction were found
    (few false negatives = high recall).
  - mAP@50: mean Average Precision at an IoU threshold of 0.50 — a single
    number summarizing precision/recall trade-off per class, averaged
    across classes, when a prediction only needs to overlap the ground
    truth box by 50%.
  - mAP@50-95: the same, averaged across IoU thresholds from 0.50 to 0.95
    in steps of 0.05 — a stricter, more comprehensive metric.

Usage:
    python training/validate.py --weights runs/e_waste/weights/best.pt
    python training/validate.py --weights models/e_waste_yolo.pt --split test
"""
import argparse
from pathlib import Path

from ultralytics import YOLO

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA_YAML = PROJECT_ROOT / "dataset" / "data.yaml"


def main():
    parser = argparse.ArgumentParser(description="Validate the E-WasteGuard AI YOLO model.")
    parser.add_argument("--weights", required=True, help="Path to a trained .pt checkpoint")
    parser.add_argument("--data", default=str(DEFAULT_DATA_YAML))
    parser.add_argument("--split", default="val", choices=["val", "test"])
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--device", default="auto")
    args = parser.parse_args()

    weights_path = Path(args.weights)
    if not weights_path.exists():
        raise SystemExit(f"Weights file not found: {weights_path}")

    device = args.device
    if device == "auto":
        import torch
        device = "0" if torch.cuda.is_available() else "cpu"

    model = YOLO(str(weights_path))
    metrics = model.val(
        data=args.data,
        split=args.split,
        imgsz=args.imgsz,
        device=device,
        plots=True,  # generates confusion matrix + PR curves under runs/.../val*
    )

    print("\n===== E-WasteGuard AI — Validation Results =====")
    print(f"Split evaluated : {args.split}")
    print(f"Precision (B)   : {metrics.box.mp:.4f}")
    print(f"Recall (B)      : {metrics.box.mr:.4f}")
    print(f"mAP@50          : {metrics.box.map50:.4f}")
    print(f"mAP@50-95       : {metrics.box.map:.4f}")

    print("\nPer-class mAP@50-95:")
    names = model.names
    for i, ap in enumerate(metrics.box.maps):
        class_name = names.get(i, f"class_{i}")
        print(f"  {class_name:15s}: {ap:.4f}")

    print(
        "\nNote: mAP is not the same as classification accuracy. See the "
        "docstring at the top of this script (or docs/MODEL_TRAINING.md) "
        "for definitions of each metric."
    )
    print("\nConfusion matrix and plots saved under the run directory printed above by Ultralytics.")


if __name__ == "__main__":
    main()
