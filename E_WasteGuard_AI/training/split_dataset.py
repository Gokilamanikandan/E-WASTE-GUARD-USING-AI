#!/usr/bin/env python3
"""
split_dataset.py — split a flat folder of raw images+labels into
dataset/images/{train,val,test} and dataset/labels/{train,val,test}.

Expects a source folder with matching image/label pairs (same stem):
    raw/
      battery_001.jpg
      battery_001.txt
      pcb_014.jpg
      pcb_014.txt
      ...

Usage:
    python training/split_dataset.py --source raw --dest dataset --train 0.7 --val 0.2 --test 0.1
"""
import argparse
import random
import shutil
from pathlib import Path

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def main():
    parser = argparse.ArgumentParser(description="Split raw image+label pairs into train/val/test.")
    parser.add_argument("--source", required=True, help="Folder containing raw images + .txt labels")
    parser.add_argument("--dest", default="dataset", help="Destination dataset root")
    parser.add_argument("--train", type=float, default=0.7)
    parser.add_argument("--val", type=float, default=0.2)
    parser.add_argument("--test", type=float, default=0.1)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--copy", action="store_true", help="Copy files instead of moving them")
    args = parser.parse_args()

    ratios = args.train + args.val + args.test
    if abs(ratios - 1.0) > 1e-6:
        raise SystemExit(f"train+val+test must sum to 1.0, got {ratios}")

    source = Path(args.source)
    dest = Path(args.dest)

    images = sorted([p for p in source.iterdir() if p.suffix.lower() in IMAGE_EXTS])
    pairs = []
    skipped = []
    for img in images:
        label = img.with_suffix(".txt")
        if label.exists():
            pairs.append((img, label))
        else:
            skipped.append(img)

    if skipped:
        print(f"[WARN] Skipping {len(skipped)} image(s) with no matching label file:")
        for p in skipped[:10]:
            print(f"  - {p.name}")
        if len(skipped) > 10:
            print(f"  ... and {len(skipped) - 10} more")

    random.seed(args.seed)
    random.shuffle(pairs)

    n = len(pairs)
    n_train = int(n * args.train)
    n_val = int(n * args.val)
    splits = {
        "train": pairs[:n_train],
        "val": pairs[n_train:n_train + n_val],
        "test": pairs[n_train + n_val:],
    }

    transfer = shutil.copy2 if args.copy else shutil.move

    for split_name, split_pairs in splits.items():
        img_dir = dest / "images" / split_name
        lbl_dir = dest / "labels" / split_name
        img_dir.mkdir(parents=True, exist_ok=True)
        lbl_dir.mkdir(parents=True, exist_ok=True)

        for img_path, lbl_path in split_pairs:
            transfer(str(img_path), str(img_dir / img_path.name))
            transfer(str(lbl_path), str(lbl_dir / lbl_path.name))

        print(f"[{split_name}] {len(split_pairs)} image/label pairs")

    print(f"\nDone. Total pairs processed: {n} (skipped: {len(skipped)})")


if __name__ == "__main__":
    main()
