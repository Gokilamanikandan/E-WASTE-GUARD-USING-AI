#!/usr/bin/env python3
"""
predict.py — run the trained model on a single image and print/save results.

Usage:
    python training/predict.py --weights runs/e_waste/weights/best.pt --source test.jpg
    python training/predict.py --weights models/e_waste_yolo.pt --source test.jpg --conf 0.4
"""
import argparse
from pathlib import Path

from ultralytics import YOLO


def main():
    parser = argparse.ArgumentParser(description="Run E-WasteGuard AI YOLO inference on one image.")
    parser.add_argument("--weights", required=True)
    parser.add_argument("--source", required=True, help="Path to an image file")
    parser.add_argument("--conf", type=float, default=0.25)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--device", default="auto")
    parser.add_argument("--out-dir", default="runs/predict")
    args = parser.parse_args()

    weights_path = Path(args.weights)
    source_path = Path(args.source)
    if not weights_path.exists():
        raise SystemExit(f"Weights file not found: {weights_path}")
    if not source_path.exists():
        raise SystemExit(f"Source image not found: {source_path}")

    device = args.device
    if device == "auto":
        import torch
        device = "0" if torch.cuda.is_available() else "cpu"

    model = YOLO(str(weights_path))
    results = model.predict(
        source=str(source_path),
        conf=args.conf,
        imgsz=args.imgsz,
        device=device,
        save=True,
        project=args.out_dir,
        name="run",
        exist_ok=True,
    )

    result = results[0]
    print(f"\n===== Detections for {source_path.name} =====")
    if len(result.boxes) == 0:
        print("No objects detected above the confidence threshold.")
    for box in result.boxes:
        cls_id = int(box.cls.item())
        conf = float(box.conf.item())
        xyxy = box.xyxy[0].tolist()
        class_name = result.names.get(cls_id, f"class_{cls_id}")
        print(f"  {class_name:15s} conf={conf:.3f}  box=({xyxy[0]:.1f}, {xyxy[1]:.1f}, {xyxy[2]:.1f}, {xyxy[3]:.1f})")

    print(f"\nAnnotated image saved under: {args.out_dir}/run/")


if __name__ == "__main__":
    main()
