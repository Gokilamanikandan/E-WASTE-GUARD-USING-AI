"""
Dataset validation tests.

These build tiny synthetic dataset fixtures in a temp directory (missing
labels, invalid class ids, empty annotations, duplicate images) and assert
that training/dataset_check.py's checking logic catches each issue. This
avoids depending on any real dataset being present in the repo.

Run with:
    pytest tests/test_dataset_validation.py -v
"""
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "training"))
import dataset_check  # noqa: E402


NUM_CLASSES = 10


@pytest.fixture
def tmp_dataset(tmp_path):
    d = tmp_path / "dataset"
    (d / "images" / "train").mkdir(parents=True)
    (d / "labels" / "train").mkdir(parents=True)
    yield d


def _write_jpeg(path: Path):
    # 1x1 minimal valid JPEG-ish placeholder is unnecessary here since
    # dataset_check only reads label text files + filenames for these tests.
    path.write_bytes(b"\xff\xd8\xff\xd9")  # minimal JPEG SOI/EOI marker bytes


def test_missing_label_detected(tmp_dataset):
    _write_jpeg(tmp_dataset / "images" / "train" / "battery_001.jpg")
    report = dataset_check.check_split(tmp_dataset, "train", NUM_CLASSES)
    assert any("battery_001" in p for p in report["missing_labels"])


def test_missing_image_detected(tmp_dataset):
    (tmp_dataset / "labels" / "train" / "orphan_001.txt").write_text("0 0.5 0.5 0.2 0.2\n")
    report = dataset_check.check_split(tmp_dataset, "train", NUM_CLASSES)
    assert any("orphan_001" in p for p in report["missing_images"])


def test_invalid_class_id_detected(tmp_dataset):
    _write_jpeg(tmp_dataset / "images" / "train" / "bad_001.jpg")
    (tmp_dataset / "labels" / "train" / "bad_001.txt").write_text("99 0.5 0.5 0.2 0.2\n")
    report = dataset_check.check_split(tmp_dataset, "train", NUM_CLASSES)
    assert any("class_id=99" in p for p in report["invalid_class_ids"])


def test_malformed_line_detected(tmp_dataset):
    _write_jpeg(tmp_dataset / "images" / "train" / "malformed_001.jpg")
    (tmp_dataset / "labels" / "train" / "malformed_001.txt").write_text("0 0.5 0.5\n")
    report = dataset_check.check_split(tmp_dataset, "train", NUM_CLASSES)
    assert len(report["malformed_lines"]) == 1


def test_empty_annotation_detected(tmp_dataset):
    _write_jpeg(tmp_dataset / "images" / "train" / "empty_001.jpg")
    (tmp_dataset / "labels" / "train" / "empty_001.txt").write_text("")
    report = dataset_check.check_split(tmp_dataset, "train", NUM_CLASSES)
    assert any("empty_001" in p for p in report["empty_annotations"])


def test_duplicate_filenames_detected_via_hash(tmp_dataset):
    img1 = tmp_dataset / "images" / "train" / "dup_a.jpg"
    img2 = tmp_dataset / "images" / "train" / "dup_b.jpg"
    _write_jpeg(img1)
    shutil.copy(img1, img2)
    (tmp_dataset / "labels" / "train" / "dup_a.txt").write_text("0 0.5 0.5 0.2 0.2\n")
    (tmp_dataset / "labels" / "train" / "dup_b.txt").write_text("0 0.5 0.5 0.2 0.2\n")

    report = dataset_check.check_split(tmp_dataset, "train", NUM_CLASSES)
    hashes = list(report["hashes"].keys())
    assert len(hashes) == 2
    assert len(set(hashes)) == 1  # both files hash identically -> duplicate
