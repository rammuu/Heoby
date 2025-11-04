"""Aggregate AI Hub wildlife JSON annotations into a single COCO dataset and tidy images.

This script ingests the raw directory layout shipped by
`175. 야생동물 활동 영상 데이터` (and similar AI Hub releases) where each image/frame
has its own JSON label file nested inside species-specific folders. It walks the tree,
extracts bounding boxes, builds train/val/test COCO JSON files, and copies (or symlinks)
images into the desired processed layout.

Example:
    python -m src.data.prepare_aihub_wildlife \
        --raw-root data/aihub_wildlife \
        --output-dir data/processed/wildlife_coco \
        --copy-mode copy

This produces:
    data/processed/wildlife_coco/
        images/train/*.jpg
        images/val/*.jpg
        images/test/*.jpg
        annotations/train.json
        annotations/val.json
        annotations/test.json

Afterwards, run `python -m src.data.convert_aihub_to_yolo` on the generated COCO JSON
to obtain the Ultralytics YOLO format.
"""

from __future__ import annotations

import argparse
import json
import logging
import shutil
from dataclasses import dataclass
from itertools import count
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import cv2
import os
import re

LOGGER = logging.getLogger(__name__)

SplitType = str


@dataclass
class BoundingBox:
    x: float
    y: float
    width: float
    height: float
    category_name: str


@dataclass
class Sample:
    image_path: Path
    split: SplitType
    width: int
    height: int
    boxes: List[BoundingBox]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Aggregate AI Hub wildlife JSON annotations into COCO format.")
    parser.add_argument("--raw-root", type=Path, required=True, help="Root directory containing AI Hub raw data.")
    parser.add_argument("--output-dir", type=Path, required=True, help="Destination directory for processed COCO dataset.")
    parser.add_argument(
        "--copy-mode",
        choices={"copy", "symlink", "rel_symlink"},
        default="copy",
        help="How to place images in the processed directory (default: copy).",
    )
    parser.add_argument(
        "--image-ext",
        nargs="+",
        default=[".jpg", ".jpeg", ".png", ".JPG", ".PNG"],
        help="Extensions to consider when searching for source images.",
    )
    parser.add_argument(
        "--default-split",
        choices={"train", "val", "test"},
        default="train",
        help="Split to use when it cannot be inferred from directory names.",
    )
    parser.add_argument("--limit", type=int, help="Debug: limit number of samples converted.")
    parser.add_argument("--log-level", default="INFO", help="Logging level (e.g. INFO, DEBUG).")
    return parser.parse_args()


# -------------------------
# Fast directory traversal
# -------------------------

def build_image_index(image_root: Path, extensions: Sequence[str]) -> Dict[str, Path]:
    """
    Walk image_root ONCE (os.walk uses scandir under the hood) and build {stem: full_path} index.

    Note:
        - We keep the first-seen path per stem. Adjust policy if duplicates matter for you.
    """
    lower_exts = tuple(e.lower() for e in extensions)
    index: Dict[str, Path] = {}
    for dirpath, _, filenames in os.walk(image_root):
        d = Path(dirpath)
        for fn in filenames:
            # match by extension (case-insensitive)
            if not any(fn.lower().endswith(ext) for ext in lower_exts):
                continue
            stem = Path(fn).stem
            index.setdefault(stem, d / fn)
    LOGGER.info("Built image index with %d entries from %s", len(index), image_root)
    return index


# -------------------------
# JSON discovery & helpers
# -------------------------

def iter_json_files(root: Path) -> Iterable[Path]:
    # rglob for JSON listing is OK (one pass), the heavy cost was per-JSON image search
    yield from root.rglob("*.json")


def infer_split(json_path: Path, default: SplitType = "train") -> SplitType:
    parts = [part.lower() for part in json_path.parts]
    if any("train" in p or "training" in p or "학습" in p for p in parts):
        return "train"
    if any("val" in p or "validation" in p or "검증" in p for p in parts):
        return "val"
    if any("test" in p or "테스트" in p or "평가" in p for p in parts):
        return "test"
    return default


def candidate_image_stems(json_path: Path) -> List[str]:
    stem = json_path.stem
    stems = {stem}
    # Some AI Hub filenames include extra dots like A11_..._000009.599.json -> image may be 000009.jpg
    if "." in stem:
        stems.add(stem.split(".")[0])
        stems.add(stem.rsplit(".", 1)[0])
    return list(stems)


def try_replace_labels_with_sources(path: Path) -> List[Path]:
    """Heuristic: map labeling dirs to source/image dirs for direct path guesses."""
    replacements = []
    keywords = [
        ("라벨링데이터", "원천데이터"),
        ("라벨링 데이터", "원천 데이터"),
        ("label", "source"),
        ("labels", "images"),
    ]
    path_str = str(path)
    for src, dst in keywords:
        if src in path_str:
            replacements.append(Path(path_str.replace(src, dst)))
    return replacements


def find_image_for_json(
    json_path: Path,
    raw_root: Path,
    extensions: Sequence[str],
    *,
    image_index: Dict[str, Path],
) -> Path:
    """
    O(1) lookup using pre-built image_index.
    1) Try direct dir replacements (라벨링데이터 -> 원천데이터) near the JSON
    2) Then try {stem: path} dictionary
    """
    # 1) Direct path guess via dir replacement
    stem_candidates = candidate_image_stems(json_path)
    for parent in [json_path.parent, *json_path.parents]:
        for repl in try_replace_labels_with_sources(parent):
            for stem in stem_candidates:
                for ext in extensions:
                    cand = repl / f"{stem}{ext}"
                    if cand.exists():
                        return cand

    # 2) Index lookup (fast path)
    for stem in stem_candidates:
        p = image_index.get(stem)
        if p and p.exists():
            return p

    raise FileNotFoundError(f"Unable to locate image for {json_path}")


# -------------------------
# Annotation parsing
# -------------------------

def infer_species_from_path(json_path: Path) -> Optional[str]:
    """Try to infer species name from directory names like 'TL_11.노루' or similar."""
    for part in json_path.parts[::-1]:
        # pick Korean species or strings with dot number.name pattern
        m = re.search(r"[._](?P<name>[\w가-힣]+)$", part)
        if m:
            name = m.group("name")
            # Heuristic: avoid too-generic names
            if name and len(name) >= 2:
                return name
        # fallback: if the whole part is a Korean word (likely species folder)
        if re.fullmatch(r"[가-힣]{2,}", part):
            return part
    return None


def convert_bbox(bbox_obj) -> Tuple[float, float, float, float]:
    if isinstance(bbox_obj, dict):
        x = bbox_obj.get("x") or bbox_obj.get("xmin") or bbox_obj.get("left")
        y = bbox_obj.get("y") or bbox_obj.get("ymin") or bbox_obj.get("top")
        width = bbox_obj.get("w") or bbox_obj.get("width")
        height = bbox_obj.get("h") or bbox_obj.get("height")
        xmax = bbox_obj.get("xmax")
        ymax = bbox_obj.get("ymax")
        if width is None and xmax is not None and x is not None:
            width = xmax - x
        if height is None and ymax is not None and y is not None:
            height = ymax - y
        if None in {x, y, width, height}:
            raise ValueError(f"Incomplete bbox dictionary: {bbox_obj}")
        return float(x), float(y), float(width), float(height)
    if isinstance(bbox_obj, (list, tuple)) and len(bbox_obj) == 4:
        x, y, w, h = bbox_obj
        return float(x), float(y), float(w), float(h)
    if isinstance(bbox_obj, (list, tuple)) and len(bbox_obj) == 2:
        p1, p2 = bbox_obj
        if all(isinstance(p, (list, tuple)) and len(p) == 2 for p in (p1, p2)):
            x1, y1 = map(float, p1)
            x2, y2 = map(float, p2)
            x = min(x1, x2)
            y = min(y1, y2)
            w = abs(x2 - x1)
            h = abs(y2 - y1)
            return x, y, w, h
    raise ValueError(f"Unsupported bbox format: {bbox_obj}")


def extract_boxes(data: Dict, json_path: Path, default_category: str = "animal") -> List[BoundingBox]:
    """
    Extract boxes from various AI Hub-ish schemas.
    If category is missing/too generic, fallback to species inferred from path.
    """
    annotations_candidates = []
    if "annotations" in data and isinstance(data["annotations"], list):
        annotations_candidates = data["annotations"]
    elif "annotations" in data.get("outputs", {}):
        annotations_candidates = data["outputs"]["annotations"]
    elif "objects" in data and isinstance(data["objects"], list):
        annotations_candidates = data["objects"]

    boxes: List[BoundingBox] = []
    for ann in annotations_candidates:
        if not isinstance(ann, dict):
            continue
        bbox = ann.get("bbox") or ann.get("box") or ann.get("points")
        if not bbox:
            continue
        x, y, w, h = convert_bbox(bbox)
        if w <= 0 or h <= 0:
            continue

        category = (
            ann.get("class")
            or ann.get("category")
            or ann.get("label")
            or ann.get("species")
        )

        # Fallback: derive species from path when label is missing or too generic
        if not category or str(category).strip() in {"animal", "mammal", "포유류", "포유동물강"}:
            sp = infer_species_from_path(json_path)
            if sp:
                category = sp
        if not category:
            category = default_category

        boxes.append(BoundingBox(x=x, y=y, width=w, height=h, category_name=str(category)))
    return boxes


def determine_image_size(data: Dict, image_path: Path) -> Tuple[int, int]:
    # width/height may be stored at various keys
    width = data.get("width") or data.get("image_width")
    height = data.get("height") or data.get("image_height")
    if "image" in data and isinstance(data["image"], dict):
        width = width or data["image"].get("width")
        height = height or data["image"].get("height")

    if width is None or height is None:
        img = cv2.imread(str(image_path))
        if img is None:
            raise ValueError(f"Unable to read image to determine size: {image_path}")
        height, width = img.shape[:2]

    return int(width), int(height)


# -------------------------
# Pipeline
# -------------------------

def load_samples(
    raw_root: Path,
    extensions: Sequence[str],
    limit: Optional[int] = None,
    default_split: SplitType = "train",
    *,
    image_index: Dict[str, Path],
) -> List[Sample]:
    samples: List[Sample] = []
    for idx, json_path in enumerate(iter_json_files(raw_root)):
        if limit is not None and idx >= limit:
            break
        try:
            text = json_path.read_text(encoding="utf-8")
            data = json.loads(text)
        except Exception as e:
            LOGGER.warning("Skipping %s (JSON load error: %s)", json_path, e)
            continue

        try:
            image_path = find_image_for_json(json_path, raw_root, extensions, image_index=image_index)
        except FileNotFoundError:
            LOGGER.warning("Skipping %s (image not found)", json_path)
            continue

        split = infer_split(json_path, default_split)
        boxes = extract_boxes(data, json_path=json_path)
        if not boxes:
            LOGGER.warning("Skipping %s (no bounding boxes found)", json_path)
            continue

        try:
            width, height = determine_image_size(data, image_path)
        except Exception as e:
            LOGGER.warning("Skipping %s (image size error: %s)", json_path, e)
            continue

        samples.append(Sample(image_path=image_path, split=split, width=width, height=height, boxes=boxes))

    LOGGER.info("Loaded %d labelled samples", len(samples))
    return samples


def copy_image(src: Path, dst: Path, mode: str) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if mode == "copy":
        shutil.copy2(src, dst)
    elif mode == "symlink":
        if dst.exists():
            dst.unlink()
        dst.symlink_to(src)
    elif mode == "rel_symlink":
        if dst.exists():
            dst.unlink()
        relative = Path(os.path.relpath(src, start=dst.parent))
        dst.symlink_to(relative)
    else:
        raise ValueError(f"Unknown copy mode: {mode}")


def build_coco(
    samples: List[Sample],
    output_dir: Path,
    copy_mode: str,
) -> None:
    splits = {"train": {"images": [], "annotations": []}, "val": {"images": [], "annotations": []}, "test": {"images": [], "annotations": []}}
    all_images: List[Dict] = []
    all_annotations: List[Dict] = []
    category_to_id: Dict[str, int] = {}
    category_id_counter = count(start=1)  # COCO category ids can start at 1
    image_id_counter = count(start=1)
    annotation_id_counter = count(start=1)

    for sample in samples:
        split = sample.split if sample.split in splits else "train"
        image_id = next(image_id_counter)
        image_rel_path = Path(split) / sample.image_path.name
        copy_image(sample.image_path, output_dir / "images" / image_rel_path, copy_mode)

        image_entry = {
            "id": image_id,
            "file_name": str(image_rel_path),
            "width": sample.width,
            "height": sample.height,
            "split": split,
        }
        splits[split]["images"].append(image_entry)
        all_images.append(image_entry.copy())

        for box in sample.boxes:
            if box.category_name not in category_to_id:
                category_to_id[box.category_name] = next(category_id_counter)
            category_id = category_to_id[box.category_name]
            annotation_entry = {
                "id": next(annotation_id_counter),
                "image_id": image_id,
                "category_id": category_id,
                "bbox": [box.x, box.y, box.width, box.height],
                "area": box.width * box.height,
                "iscrowd": 0,
            }
            splits[split]["annotations"].append(annotation_entry)
            all_annotations.append(annotation_entry.copy())

    categories = [{"id": cid, "name": name} for name, cid in sorted(category_to_id.items(), key=lambda item: item[1])]

    annotations_dir = output_dir / "annotations"
    annotations_dir.mkdir(parents=True, exist_ok=True)

    for split_name, content in splits.items():
        if not content["images"]:
            continue
        coco_dict = {
            "images": content["images"],
            "annotations": content["annotations"],
            "categories": categories,
        }
        output_path = annotations_dir / f"{split_name}.json"
        output_path.write_text(json.dumps(coco_dict, indent=2, ensure_ascii=False), encoding="utf-8")
        LOGGER.info("Wrote %s with %d images / %d annotations", output_path, len(content["images"]), len(content["annotations"]))

    if all_images:
        all_dict = {
            "images": all_images,
            "annotations": all_annotations,
            "categories": categories,
        }
        all_path = annotations_dir / "all.json"
        all_path.write_text(json.dumps(all_dict, indent=2, ensure_ascii=False), encoding="utf-8")
        LOGGER.info("Wrote %s (aggregate of all splits)", all_path)


def _find_image_root(raw_root: Path) -> Path:
    """
    Choose the most likely image root. Prefer '원천데이터' or 'images'-like dirs if present.
    Fallback to raw_root.
    """
    candidates = [
        raw_root / "원천데이터",
        raw_root / "원천 데이터",
        raw_root / "images",
        raw_root / "image",
        raw_root,
    ]
    for c in candidates:
        if c.exists():
            return c
    return raw_root


def main() -> None:
    args = parse_args()
    logging.basicConfig(level=getattr(logging, args.log_level.upper(), logging.INFO), format="%(levelname)s: %(message)s")

    raw_root = args.raw_root
    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    image_root = _find_image_root(raw_root)
    # Single pass over the filesystem (fast): build {stem: path} index
    image_index = build_image_index(image_root, extensions=args.image_ext)

    samples = load_samples(
        raw_root=raw_root,
        extensions=args.image_ext,
        limit=args.limit,
        default_split=args.default_split,
        image_index=image_index,
    )
    if not samples:
        LOGGER.error("No samples with bounding boxes were found. Please verify the raw directory structure.")
        return

    build_coco(samples=samples, output_dir=output_dir, copy_mode=args.copy_mode)
    LOGGER.info("COCO dataset ready at %s", output_dir)


if __name__ == "__main__":  # pragma: no cover
    main()
