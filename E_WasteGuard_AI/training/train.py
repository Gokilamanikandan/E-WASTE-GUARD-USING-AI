#!/usr/bin/env python3
"""
train.py — train the custom E-WasteGuard YOLO model.

Resolves dataset/data.yaml to an absolute path so training works regardless
of the current working directory it's launched from.

Usage:
    python training/train.py
    python training/train.py --epochs 150 --imgsz 640 --batch 16 --device cpu
    python training/train.py --epochs 100 --device 0        # first GPU
"""
import argparse
import os
from pathlib import Path

import torch
from ultralytics import YOLO

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA_YAML = PROJECT_ROOT / "dataset" / "data.yaml"
DEFAULT_RUNS_DIR = PROJECT_ROOT / "runs"


def resolve_device(requested: str) -> str:
    """Pick CPU automatically if CUDA isn't available, never hard-fail on GPU-only code."""
    if requested != "auto":
        return requested
    return "0" if torch.cuda.is_available() else "cpu"


def main():
    parser = argparse.ArgumentParser(description="Train the E-WasteGuard AI YOLO model.")
    parser.add_argument("--data", default=str(DEFAULT_DATA_YAML), help="Path to data.yaml")
    parser.add_argument("--weights", default="yolov8n.pt",
                         help="Pretrained checkpoint to start transfer learning from")
    parser.add_argument("--epochs", type=int, default=int(os.getenv("EWG_EPOCHS", 100)))
    parser.add_argument("--imgsz", type=int, default=int(os.getenv("EWG_IMGSZ", 640)))
    parser.add_argument("--batch", default=os.getenv("EWG_BATCH", "-1"),
                         help="Batch size, or -1 for Ultralytics auto-batch")
    parser.add_argument("--device", default=os.getenv("EWG_DEVICE", "auto"),
                         help="'auto', 'cpu', '0', '0,1', etc.")
    parser.add_argument("--workers", type=int, default=int(os.getenv("EWG_WORKERS", 4)))
    parser.add_argument("--patience", type=int, default=int(os.getenv("EWG_PATIENCE", 20)))
    parser.add_argument("--project", default=str(DEFAULT_RUNS_DIR))
    parser.add_argument("--name", default="e_waste")
    args = parser.parse_args()

    data_yaml = Path(args.data).resolve()
    if not data_yaml.exists():
        raise SystemExit(f"data.yaml not found at {data_yaml}. Check --data or your working directory.")

    device = resolve_device(args.device)
    try:
        batch = int(args.batch)
    except ValueError:
        batch = -1

    print(f"[train.py] data.yaml     : {data_yaml}")
    print(f"[train.py] base weights  : {args.weights}")
    print(f"[train.py] epochs        : {args.epochs}")
    print(f"[train.py] imgsz         : {args.imgsz}")
    print(f"[train.py] batch         : {batch}")
    print(f"[train.py] device        : {device}")
    print(f"[train.py] patience      : {args.patience}")
    print(f"[train.py] output        : {args.project}/{args.name}/weights/best.pt")

    model = YOLO(args.weights)
    model.train(
        data=str(data_yaml),
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=batch,
        device=device,
        workers=args.workers,
        patience=args.patience,
        project=args.project,
        name=args.name,
        exist_ok=True,
    )

    best_path = Path(args.project) / args.name / "weights" / "best.pt"
    print("\n[train.py] Training complete.")
    print(f"[train.py] Best weights saved to: {best_path}")
    print("[train.py] To use them in the app, copy this file to models/e_waste_yolo.pt, e.g.:")
    print(f"    copy \"{best_path}\" \"{PROJECT_ROOT / 'models' / 'e_waste_yolo.pt'}\"   (Windows)")
    print(f"    cp \"{best_path}\" \"{PROJECT_ROOT / 'models' / 'e_waste_yolo.pt'}\"    (Linux/Mac)")


if __name__ == "__main__":
    main()
