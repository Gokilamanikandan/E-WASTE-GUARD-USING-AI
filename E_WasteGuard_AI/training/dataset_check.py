#!/usr/bin/env python3
"""
dataset_check.py — validate the YOLO dataset for E-WasteGuard AI.

Checks:
  * missing images (label exists, image doesn't)
  * missing labels (image exists, label doesn't)
  * invalid class IDs (outside 0..nc-1)
  * malformed YOLO label lines (wrong token count / non-numeric / out of 0-1 range)
  * empty annotation files
  * class distribution per split
  * potential duplicate images (identical file hash, possibly across splits ->
    train/test leakage risk)

Usage:
    python training/dataset_check.py
    python training/dataset_check.py --dataset-dir dataset --report dataset_report.md
"""
import argparse
import hashlib
import sys
from collections import defaultdict
from pathlib import Path

import yaml

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def load_class_names(data_yaml: Path) -> dict:
    with open(data_yaml, "r") as f:
        data = yaml.safe_load(f)
    names = data.get("names", {})
    # yaml may load keys as int already; normalize
    return {int(k): v for k, v in names.items()}


def file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def check_split(dataset_dir: Path, split: str, num_classes: int) -> dict:
    images_dir = dataset_dir / "images" / split
    labels_dir = dataset_dir / "labels" / split

    report = {
        "split": split,
        "missing_labels": [],
        "missing_images": [],
        "invalid_class_ids": [],
        "malformed_lines": [],
        "empty_annotations": [],
        "class_counts": defaultdict(int),
        "image_count": 0,
        "hashes": {},  # hash -> filepath
    }

    if not images_dir.exists():
        print(f"[WARN] {images_dir} does not exist.")
        return report

    image_files = {p.stem: p for p in images_dir.iterdir() if p.suffix.lower() in IMAGE_EXTS}
    label_files = {p.stem: p for p in labels_dir.iterdir()} if labels_dir.exists() else {}

    report["image_count"] = len(image_files)

    for stem, img_path in image_files.items():
        if stem not in label_files:
            report["missing_labels"].append(str(img_path))
            continue
        report["hashes"][file_hash(img_path)] = str(img_path)

    for stem, label_path in label_files.items():
        if stem not in image_files:
            report["missing_images"].append(str(label_path))
            continue

        lines = [l for l in label_path.read_text().splitlines() if l.strip()]
        if not lines:
            report["empty_annotations"].append(str(label_path))
            continue

        for line_no, line in enumerate(lines, 1):
            tokens = line.strip().split()
            if len(tokens) != 5:
                report["malformed_lines"].append(f"{label_path}:{line_no} (expected 5 tokens, got {len(tokens)})")
                continue
            try:
                cls_id = int(tokens[0])
                coords = [float(t) for t in tokens[1:]]
            except ValueError:
                report["malformed_lines"].append(f"{label_path}:{line_no} (non-numeric token)")
                continue

            if not (0 <= cls_id < num_classes):
                report["invalid_class_ids"].append(f"{label_path}:{line_no} (class_id={cls_id})")
            else:
                report["class_counts"][cls_id] += 1

            if any(c < 0.0 or c > 1.0 for c in coords):
                report["malformed_lines"].append(f"{label_path}:{line_no} (coordinate out of 0-1 range)")

    return report


def main():
    parser = argparse.ArgumentParser(description="Validate the E-WasteGuard YOLO dataset.")
    parser.add_argument("--dataset-dir", default="dataset", help="Path to the dataset directory")
    parser.add_argument("--report", default=None, help="Optional path to write a markdown report")
    args = parser.parse_args()

    dataset_dir = Path(args.dataset_dir).resolve()
    data_yaml = dataset_dir / "data.yaml"
    if not data_yaml.exists():
        print(f"[ERROR] {data_yaml} not found.")
        sys.exit(1)

    class_names = load_class_names(data_yaml)
    num_classes = len(class_names)

    all_hashes = defaultdict(list)
    splits_reports = []
    total_images = 0

    for split in ["train", "val", "test"]:
        report = check_split(dataset_dir, split, num_classes)
        splits_reports.append(report)
        total_images += report["image_count"]
        for h, path in report["hashes"].items():
            all_hashes[h].append(path)

    lines = ["# E-WasteGuard AI — Dataset Report\n"]
    lines.append(f"Total images across all splits: **{total_images}**\n")

    any_issues = False
    for report in splits_reports:
        split = report["split"]
        lines.append(f"\n## Split: {split}\n")
        lines.append(f"- Images: {report['image_count']}")
        lines.append(f"- Missing labels: {len(report['missing_labels'])}")
        lines.append(f"- Missing images (orphan labels): {len(report['missing_images'])}")
        lines.append(f"- Invalid class IDs: {len(report['invalid_class_ids'])}")
        lines.append(f"- Malformed lines: {len(report['malformed_lines'])}")
        lines.append(f"- Empty annotation files: {len(report['empty_annotations'])}")

        if report["class_counts"]:
            lines.append("\n**Class distribution:**\n")
            for cid, count in sorted(report["class_counts"].items()):
                lines.append(f"- {class_names.get(cid, f'class_{cid}')}: {count}")

        for key in ["missing_labels", "missing_images", "invalid_class_ids", "malformed_lines", "empty_annotations"]:
            if report[key]:
                any_issues = True

    duplicate_groups = {h: paths for h, paths in all_hashes.items() if len(paths) > 1}
    lines.append(f"\n## Potential duplicate images: {len(duplicate_groups)} group(s)\n")
    for h, paths in duplicate_groups.items():
        lines.append(f"- {', '.join(paths)}")
        splits_involved = {Path(p).parts[-2] for p in paths}  # crude split guess

    report_text = "\n".join(lines)
    print(report_text)

    if args.report:
        Path(args.report).write_text(report_text)
        print(f"\nReport written to {args.report}")

    if any_issues or duplicate_groups:
        print("\n[RESULT] Dataset validation found issues — see report above.")
        sys.exit(1)
    else:
        print("\n[RESULT] Dataset validation passed with no issues detected.")


if __name__ == "__main__":
    main()
