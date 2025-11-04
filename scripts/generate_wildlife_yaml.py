"""Generate data/wildlife.yaml for the processed YOLO dataset."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple


YOLO_ROOT = Path("data/processed/wildlife_yolo")
COCO_ALL = Path("data/processed/wildlife_coco/annotations/all.json")
OUTPUT_YAML = Path("data/wildlife.yaml")


class DatasetError(RuntimeError):
    """Custom exception for dataset issues."""


def ensure_paths() -> None:
    required = {
        "YOLO root": YOLO_ROOT,
        "labels/train": YOLO_ROOT / "labels" / "train",
        "labels/val": YOLO_ROOT / "labels" / "val",
        "images/train": YOLO_ROOT / "images" / "train",
        "images/val": YOLO_ROOT / "images" / "val",
    }
    for name, path in required.items():
        if not path.exists():
            raise DatasetError(f"Missing required path: {name} -> {path}")


def read_label_files() -> Tuple[Dict[str, List[Path]], Dict[Path, List[int]]]:
    label_dirs = {
        split: (YOLO_ROOT / "labels" / split)
        for split in ("train", "val", "test")
        if (YOLO_ROOT / "labels" / split).exists()
    }
    per_file_ids: Dict[Path, List[int]] = {}
    any_labels = False

    for split, directory in label_dirs.items():
        files = sorted(directory.rglob("*.txt"))
        if not files and split in {"train", "val"}:
            raise DatasetError(f"No label files found in {directory}")
        for file in files:
            ids: List[int] = []
            for line_num, line in enumerate(file.read_text(encoding="utf-8").splitlines(), start=1):
                stripped = line.strip()
                if not stripped:
                    continue
                parts = stripped.split()
                try:
                    class_id = int(float(parts[0]))
                except ValueError as exc:
                    raise DatasetError(f"Invalid class id in {file}:{line_num}") from exc
                if class_id < 0:
                    raise DatasetError(f"Negative class id {class_id} found in {file}:{line_num}")
                ids.append(class_id)
            per_file_ids[file] = ids
            if ids:
                any_labels = True

    if not any_labels:
        raise DatasetError("No class ids found in any YOLO label file.")
    return label_dirs, per_file_ids


def collect_label_stats(per_file_ids: Dict[Path, List[int]]) -> Tuple[List[int], int]:
    unique_ids = sorted({cid for ids in per_file_ids.values() for cid in ids})
    max_id = unique_ids[-1]
    return unique_ids, max_id


def derive_names_from_coco(max_id: int) -> Optional[List[str]]:
    if not COCO_ALL.exists():
        return None
    try:
        data = json.loads(COCO_ALL.read_text(encoding="utf-8"))
    except Exception as exc:  # pragma: no cover - invalid JSON
        print(f"[WARN] Failed to read {COCO_ALL}: {exc}", file=sys.stderr)
        return None
    categories = data.get("categories")
    if not isinstance(categories, list) or not categories:
        return None

    sorted_cats = sorted(
        (cat for cat in categories if isinstance(cat, dict)),
        key=lambda c: c.get("id", 0),
    )
    names: List[str] = []
    for idx in range(max_id + 1):
        if idx >= len(sorted_cats):
            return None
        name = sorted_cats[idx].get("name")
        if not isinstance(name, str) or not name:
            return None
        names.append(name)
    return names


def fallback_names(max_id: int) -> List[str]:
    print("[WARN] Falling back to generic class names (class_0, class_1, ...)", file=sys.stderr)
    return [f"class_{idx}" for idx in range(max_id + 1)]


def validate_ids(per_file_ids: Dict[Path, List[int]], nc: int) -> None:
    for file, ids in per_file_ids.items():
        for class_id in ids:
            if class_id >= nc:
                raise DatasetError(
                    f"Class id {class_id} in {file} exceeds nc ({nc}). "
                    "Check that class mappings are consistent."
                )


def build_yaml(names: Sequence[str]) -> str:
    lines = [
        "path: data/processed/wildlife_yolo",
        "train: images/train",
        "val: images/val",
    ]
    test_dir = YOLO_ROOT / "images" / "test"
    if test_dir.exists():
        lines.append("test: images/test")
    lines.append(f"nc: {len(names)}")
    lines.append("names:")
    for idx, name in enumerate(names):
        lines.append(f"  {idx}: {name}")
    return "\n".join(lines) + "\n"


def main() -> None:
    ensure_paths()
    _, per_file_ids = read_label_files()
    unique_ids, max_id = collect_label_stats(per_file_ids)
    if unique_ids[0] != 0:
        raise DatasetError(
            f"Class ids must start from 0, but smallest id is {unique_ids[0]}."
        )

    names = derive_names_from_coco(max_id)
    if names is None:
        names = fallback_names(max_id)

    if len(names) != max_id + 1:
        raise DatasetError(
            f"Mismatch between inferred names ({len(names)}) and max class id ({max_id})."
        )
    validate_ids(per_file_ids, len(names))

    yaml_text = build_yaml(names)
    OUTPUT_YAML.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_YAML.write_text(yaml_text, encoding="utf-8")
    print(yaml_text, end="")
    print(f"DONE: {OUTPUT_YAML}")


if __name__ == "__main__":  # pragma: no cover
    try:
        main()
    except DatasetError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)
