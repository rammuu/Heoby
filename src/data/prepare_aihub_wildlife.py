# src/data/prepare_aihub_wildlife.py
"""
Aggregate AI Hub wildlife JSON annotations into a single COCO dataset and tidy images.

- 빠른 성능: 디렉터리 전체를 1회 os.walk()로 인덱싱(O(N)) → JSON마다 O(1) 매칭
- 종명 보강: JSON의 class/category/label/species가 상위군(조강/포유강/animal 등)이면
             경로/폴더명에서 종명을 추론(fallback)하여 카테고리 분할 품질 향상
- 진행률/스킵 사유 로그: 10k개마다 Progress 로그, 스킵 카운터 표기
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import re
import shutil
from dataclasses import dataclass
from itertools import count
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import cv2

LOGGER = logging.getLogger(__name__)
SplitType = str

# --------- dataclasses ---------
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

# --------- args ---------
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Aggregate AI Hub wildlife JSON annotations into COCO format.")
    p.add_argument("--raw-root", type=Path, required=True, help="Root directory containing AI Hub raw data.")
    p.add_argument("--output-dir", type=Path, required=True, help="Destination directory for processed COCO dataset.")
    p.add_argument("--copy-mode", choices={"copy", "symlink", "rel_symlink"}, default="copy",
                   help="How to place images in processed dir.")
    p.add_argument("--image-ext", nargs="+",
                   default=[".jpg", ".jpeg", ".png", ".JPG", ".PNG", ".bmp", ".tif", ".tiff"],
                   help="Extensions to consider for images.")
    p.add_argument("--default-split", choices={"train", "val", "test"}, default="train",
                   help="Split to use when it cannot be inferred from directory names.")
    p.add_argument("--limit", type=int, help="Debug: limit number of JSONs loaded.")
    p.add_argument("--log-level", default="INFO", help="Logging level (e.g. INFO, DEBUG).")
    return p.parse_args()

# --------- filesystem helpers ---------
def iter_json_files(root: Path) -> Iterable[Path]:
    # ipynb_checkpoints 등은 스킵
    for path in root.rglob("*.json"):
        parts = [s.lower() for s in path.parts]
        if any(".ipynb_checkpoints" in s for s in parts):
            continue
        yield path

def infer_split(json_path: Path, default: SplitType = "train") -> SplitType:
    parts = [part.lower() for part in json_path.parts]
    if any(("train" in p) or ("training" in p) or ("학습" in p) for p in parts):
        return "train"
    if any(("val" in p) or ("validation" in p) or ("검증" in p) for p in parts):
        return "val"
    if any(("test" in p) or ("테스트" in p) or ("평가" in p) for p in parts):
        return "test"
    return default

def candidate_image_stems(json_path: Path) -> List[str]:
    # 예: A11_H74_...000009.599.json → ["A11_H74_...000009.599", "A11_H74_...000009"]
    stem = json_path.stem
    stems = {stem}
    if "." in stem:
        stems.add(stem.split(".")[0])
        stems.add(stem.rsplit(".", 1)[0])
    return list(stems)

def try_replace_labels_with_sources(path: Path) -> List[Path]:
    replacements: List[Path] = []
    pairs = [
        ("라벨링데이터", "원천데이터"),
        ("라벨링 데이터", "원천 데이터"),
        ("label", "source"),
        ("labels", "images"),
        ("Labels", "Images"),
    ]
    s = str(path)
    for a, b in pairs:
        if a in s:
            replacements.append(Path(s.replace(a, b)))
    return replacements

def build_image_index(raw_root: Path, extensions: Sequence[str]) -> Dict[str, Path]:
    """
    이미지 파일명을 key(stem+ext 모두 사용)로 빠르게 찾기 위한 인덱스.
    동일 stem이 여러 곳에 있을 수 있으므로 '첫 번째'를 우선 등록.
    """
    index: Dict[str, Path] = {}
    for dirpath, _, filenames in os.walk(raw_root):
        # ipynb_checkpoints 폴더 무시
        if ".ipynb_checkpoints" in dirpath:
            continue
        for fn in filenames:
            ext = os.path.splitext(fn)[1]
            if ext in extensions:
                full = Path(dirpath) / fn
                stem = os.path.splitext(fn)[0]
                # 우선순위: 정밀매칭을 위해 (stem+ext)와 stem 두 가지 키를 제공
                key1 = f"{stem}{ext}"
                key2 = stem
                index.setdefault(key1, full)
                index.setdefault(key2, full)
    LOGGER.info("Built image index with %d entries from %s", len(index), raw_root)
    return index

def find_image_for_json(json_path: Path, raw_root: Path,
                        extensions: Sequence[str], image_index: Dict[str, Path]) -> Path:
    stems = candidate_image_stems(json_path)

    # 1) 동일 디렉터리/부모/원천치환에서 정적 탐색
    candidate_dirs: List[Path] = []
    candidate_dirs.append(json_path.parent)
    if len(json_path.parents) >= 2:
        candidate_dirs.append(json_path.parent.parent)
    for parent in json_path.parents:
        candidate_dirs.append(parent)
        candidate_dirs.extend(try_replace_labels_with_sources(parent))
    candidate_dirs.append(raw_root)

    seen = set()
    for directory in candidate_dirs:
        if not directory.exists():
            continue
        if directory in seen:
            continue
        seen.add(directory)
        for stem in stems:
            for ext in extensions:
                cand = directory / f"{stem}{ext}"
                if cand.exists():
                    return cand

    # 2) 인덱스로 O(1) 탐색
    for stem in stems:
        hit = image_index.get(stem)
        if hit and hit.exists():
            return hit
        for ext in extensions:
            hit = image_index.get(f"{stem}{ext}")
            if hit and hit.exists():
                return hit

    raise FileNotFoundError("image not found")

# --------- label parsing & species fallback ---------
GENERIC_KEYS = {
    None, "", "json",
    # 한글 상위군/포괄
    "조강","포유강","파충강","양서강","어강","곤충강","무척추","동물",
    # 영문 상위군/포괄
    "animal","animals","mammal","reptile","amphibian","fish","bird","insect"
}

def infer_species_from_path(json_path: Path) -> Optional[str]:
    # TL_11.노루 / VL_03.너구리 등 패턴에서 종명 추출
    for part in json_path.parts[::-1]:
        m = re.search(r"[TV]L_\d+\.(?P<sp>[가-힣]{2,})", part)
        if m:
            return m.group("sp")
    # 라벨링데이터 바로 아래 폴더명이 순수 한글이면 종명으로 간주
    parts = list(json_path.parts)
    for i, p in enumerate(parts):
        if ("라벨" in p) or ("label" in p.lower()):
            if i + 1 < len(parts) and re.fullmatch(r"[가-힣]{2,}", parts[i + 1]):
                return parts[i + 1]
    # 후퇴: 경로에서 순수 한글 2자 이상인 폴더명 역탐색
    for part in json_path.parts[::-1]:
        if re.fullmatch(r"[가-힣]{2,}", part):
            return part
    return None

def normalize_category(name: Optional[str]) -> Optional[str]:
    if name is None:
        return None
    s = str(name).strip()
    s = s.replace(".json", "").replace(".JSON", "")
    return s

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

def determine_image_size(data: Dict, image_path: Path) -> Tuple[int, int]:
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

def extract_boxes(data: Dict, json_path: Path, default_category: str = "animal") -> List[BoundingBox]:
    # 다양한 키 스키마 흡수
    anns = []
    if "annotations" in data and isinstance(data["annotations"], list):
        anns = data["annotations"]
    elif "annotations" in data.get("outputs", {}):
        anns = data["outputs"]["annotations"]
    elif "objects" in data and isinstance(data["objects"], list):
        anns = data["objects"]

    boxes: List[BoundingBox] = []
    for ann in anns:
        if not isinstance(ann, dict):
            continue
        bbox = ann.get("bbox") or ann.get("box") or ann.get("points")
        if not bbox:
            continue
        x, y, w, h = convert_bbox(bbox)
        if w <= 0 or h <= 0:
            continue

        raw_cat = ann.get("class") or ann.get("category") or ann.get("label") or ann.get("species")
        cat = normalize_category(raw_cat)

        # 상위군/이상치면 경로에서 종명 추론
        if (not cat) or (cat in GENERIC_KEYS) or (len(cat) <= 1):
            sp = infer_species_from_path(json_path)
            if sp:
                cat = sp

        # 그래도 못 정하면 default 사용(혹은 스킵하고 싶으면 continue)
        if (not cat) or (cat in GENERIC_KEYS):
            # continue
            cat = default_category

        boxes.append(BoundingBox(x=x, y=y, width=w, height=h, category_name=str(cat)))
    return boxes

# --------- pipeline ---------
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

def load_samples(raw_root: Path,
                 extensions: Sequence[str],
                 image_index: Dict[str, Path],
                 limit: Optional[int] = None,
                 default_split: SplitType = "train") -> List[Sample]:
    samples: List[Sample] = []

    # 총 JSON 수 (진행률/스킵 통계용)
    total_json = sum(1 for _ in iter_json_files(raw_root))
    skipped_no_box = skipped_img_missing = skipped_json_err = skipped_img_err = 0

    for idx, json_path in enumerate(iter_json_files(raw_root), 1):
        if limit is not None and idx > limit:
            break

        # JSON 로드
        try:
            text = json_path.read_text(encoding="utf-8")
            data = json.loads(text)
        except Exception:
            skipped_json_err += 1
            LOGGER.warning("Skipping %s (JSON load error)", json_path)
            continue

        # 이미지 찾기
        try:
            image_path = find_image_for_json(json_path, raw_root, extensions, image_index=image_index)
        except FileNotFoundError:
            skipped_img_missing += 1
            LOGGER.warning("Skipping %s (image not found)", json_path)
            continue

        # 바운딩박스 추출(+종명 보강)
        boxes = extract_boxes(data, json_path=json_path)
        if not boxes:
            skipped_no_box += 1
            LOGGER.warning("Skipping %s (no bounding boxes found)", json_path)
            continue

        # 이미지 크기
        try:
            width, height = determine_image_size(data, image_path)
        except Exception:
            skipped_img_err += 1
            LOGGER.warning("Skipping %s (image size error)", json_path)
            continue

        split = infer_split(json_path, default_split)
        samples.append(Sample(image_path=image_path, split=split, width=width, height=height, boxes=boxes))

        # 진행률 로그 (10k 개마다)
        if idx % 10000 == 0:
            LOGGER.info(
                "Progress %d/%d (%.1f%%) kept=%d skipped[no_box=%d,img_missing=%d,json_err=%d,img_err=%d]",
                idx, total_json, 100 * idx / max(total_json, 1), len(samples),
                skipped_no_box, skipped_img_missing, skipped_json_err, skipped_img_err
            )

    LOGGER.info("Loaded %d labelled samples", len(samples))
    return samples

def build_coco(samples: List[Sample], output_dir: Path, copy_mode: str) -> None:
    splits = {"train": {"images": [], "annotations": []},
              "val": {"images": [], "annotations": []},
              "test": {"images": [], "annotations": []}}
    all_images: List[Dict] = []
    all_annotations: List[Dict] = []
    category_to_id: Dict[str, int] = {}
    category_id_counter = count(start=1)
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
            ann = {
                "id": next(annotation_id_counter),
                "image_id": image_id,
                "category_id": category_id,
                "bbox": [box.x, box.y, box.width, box.height],
                "area": box.width * box.height,
                "iscrowd": 0,
            }
            splits[split]["annotations"].append(ann)
            all_annotations.append(ann.copy())

    categories = [{"id": cid, "name": name}
                  for name, cid in sorted(category_to_id.items(), key=lambda kv: kv[1])]

    ann_dir = output_dir / "annotations"
    ann_dir.mkdir(parents=True, exist_ok=True)

    for split_name, content in splits.items():
        if not content["images"]:
            continue
        coco_dict = {"images": content["images"], "annotations": content["annotations"], "categories": categories}
        out = ann_dir / f"{split_name}.json"
        out.write_text(json.dumps(coco_dict, indent=2, ensure_ascii=False), encoding="utf-8")
        LOGGER.info("Wrote %s with %d images / %d annotations",
                    out, len(content["images"]), len(content["annotations"]))

    if all_images:
        all_dict = {"images": all_images, "annotations": all_annotations, "categories": categories}
        all_path = ann_dir / "all.json"
        all_path.write_text(json.dumps(all_dict, indent=2, ensure_ascii=False), encoding="utf-8")
        LOGGER.info("Wrote %s (aggregate of all splits)", all_path)

# --------- main ---------
def main() -> None:
    args = parse_args()
    logging.basicConfig(level=getattr(logging, args.log_level.upper(), logging.INFO),
                        format="%(levelname)s: %(message)s")

    raw_root: Path = args.raw_root
    output_dir: Path = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    # 1) 이미지 인덱스 1회 구축
    image_index = build_image_index(raw_root, args.image_ext)

    # 2) 샘플 로드(라벨 파싱 + 종명 보강)
    samples = load_samples(raw_root=raw_root,
                           extensions=args.image_ext,
                           image_index=image_index,
                           limit=args.limit,
                           default_split=args.default_split)
    if not samples:
        LOGGER.error("No samples with bounding boxes were found. Please verify the raw directory structure.")
        return

    # 3) COCO 쓰기
    build_coco(samples=samples, output_dir=output_dir, copy_mode=args.copy_mode)
    LOGGER.info("COCO dataset ready at %s", output_dir)

if __name__ == "__main__":  # pragma: no cover
    main()
