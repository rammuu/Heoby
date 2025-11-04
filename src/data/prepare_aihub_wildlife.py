# src/data/prepare_aihub_wildlife.py
"""
AI Hub '야생동물 활동 영상 데이터' 계열 JSON 라벨을 COCO로 집계하는 스크립트.

핵심 정책
- 카테고리는 무조건 '폴더 경로'에서 종명만 추출해 사용한다.
  (JSON의 class/category/label/species는 사용하지 않음 → '포유동물강' 같은 상위군 유입 차단)
- 이미지 검색은 한 번의 전체 walk로 인덱스를 만든 뒤 O(1)에 가깝게 조회.
- 진행률/스킵 사유를 INFO 레벨로 주기적으로 출력.

산출물
- {output}/images/{train,val,test}/*.jpg
- {output}/annotations/{train,val,test,all}.json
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

# ---------------- dataclasses ----------------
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

# ---------------- args ----------------
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Aggregate AI Hub wildlife annotations into COCO.")
    p.add_argument("--raw-root", type=Path, required=True, help="AI Hub raw root directory.")
    p.add_argument("--output-dir", type=Path, required=True, help="Output directory for COCO dataset.")
    p.add_argument("--copy-mode", choices={"copy", "symlink", "rel_symlink"}, default="copy",
                   help="How to place images in processed dir.")
    p.add_argument("--image-ext", nargs="+",
                   default=[".jpg", ".jpeg", ".png", ".JPG", ".PNG", ".bmp", ".tif", ".tiff"],
                   help="Image extensions to consider.")
    p.add_argument("--default-split", choices={"train", "val", "test"}, default="train",
                   help="Fallback split when not deducible from path.")
    p.add_argument("--limit", type=int, help="Debug: limit number of JSONs to process.")
    p.add_argument("--log-level", default="INFO", help="Logging level.")
    return p.parse_args()

# ---------------- fs helpers ----------------
def iter_json_files(root: Path) -> Iterable[Path]:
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
    stem = json_path.stem  # e.g., A11_H74_...000009.599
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
    raw_root 전체를 1회 walk하여 이미지 경로 인덱스 생성.
    key: stem, stem+ext 둘 다 등록 → JSON의 stem 변형에도 유연 대응.
    """
    index: Dict[str, Path] = {}
    for dirpath, _, filenames in os.walk(raw_root):
        if ".ipynb_checkpoints" in dirpath:
            continue
        for fn in filenames:
            ext = os.path.splitext(fn)[1]
            if ext in extensions:
                full = Path(dirpath) / fn
                stem = os.path.splitext(fn)[0]
                index.setdefault(stem, full)
                index.setdefault(f"{stem}{ext}", full)
    LOGGER.info("Built image index with %d entries from %s", len(index), raw_root)
    return index

def find_image_for_json(json_path: Path, raw_root: Path,
                        extensions: Sequence[str], image_index: Dict[str, Path]) -> Path:
    stems = candidate_image_stems(json_path)

    # 1) 주변 정적 탐색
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

    # 2) 인덱스 검색
    for stem in stems:
        hit = image_index.get(stem)
        if hit and hit.exists():
            return hit
        for ext in extensions:
            hit = image_index.get(f"{stem}{ext}")
            if hit and hit.exists():
                return hit

    raise FileNotFoundError("image not found")

# ---------------- species from PATH ONLY ----------------
# JSON의 category/label 등은 전혀 쓰지 않음. 경로에서만 종명을 추출.
def infer_species_from_path(json_path: Path) -> Optional[str]:
    # TL_11.노루 / VL_03.너구리 등의 패턴
    for part in json_path.parts[::-1]:
        m = re.search(r"[TV]L_\d+\.(?P<sp>[가-힣]{2,})", part)
        if m:
            return m.group("sp")

    # "라벨링데이터" 바로 다음 폴더가 순수 한글이면 종명으로 간주
    parts = list(json_path.parts)
    for i, p in enumerate(parts):
        if ("라벨" in p) or ("label" in p.lower()):
            if i + 1 < len(parts) and re.fullmatch(r"[가-힣]{2,}", parts[i + 1]):
                return parts[i + 1]

    # 후퇴: 경로 끝쪽에서 순수 한글(2자+) 폴더명 하나 찾기
    for part in json_path.parts[::-1]:
        if re.fullmatch(r"[가-힣]{2,}", part):
            return part
    return None

# ---------------- bbox & size ----------------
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

# ---------------- parsing (PATH-only species) ----------------
def extract_boxes(data: Dict, json_path: Path) -> List[BoundingBox]:
    # annotation 리스트 위치 통일
    if "annotations" in data and isinstance(data["annotations"], list):
        anns = data["annotations"]
    elif "annotations" in data.get("outputs", {}):
        anns = data["outputs"]["annotations"]
    elif "objects" in data and isinstance(data["objects"], list):
        anns = data["objects"]
    else:
        return []

    # 종명은 경로에서만 뽑는다
    species = infer_species_from_path(json_path)
    if not species:
        # 종명을 못 뽑으면 상위군/이상치 가능성이 커서 통째로 스킵
        return []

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
        boxes.append(BoundingBox(x=x, y=y, width=w, height=h, category_name=species))
    return boxes

# ---------------- pipeline ----------------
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
    total_json = sum(1 for _ in iter_json_files(raw_root))
    skipped_no_box = skipped_img_missing = skipped_json_err = skipped_img_err = skipped_no_species = 0

    for idx, json_path in enumerate(iter_json_files(raw_root), 1):
        if limit is not None and idx > limit:
            break

        # JSON 로드
        try:
            data = json.loads(json_path.read_text(encoding="utf-8"))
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

        # 박스 추출(종명은 경로에서만)
        boxes = extract_boxes(data, json_path=json_path)
        if not boxes:
            # 어떤 사유인지 대략 구분
            sp = infer_species_from_path(json_path)
            if not sp:
                skipped_no_species += 1
                LOGGER.warning("Skipping %s (no species name inferred from path)", json_path)
            else:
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

        if idx % 10000 == 0:
            LOGGER.info(
                "Progress %d/%d (%.1f%%) kept=%d skipped[no_box=%d,no_species=%d,img_missing=%d,json_err=%d,img_err=%d]",
                idx, total_json, 100 * idx / max(total_json, 1), len(samples),
                skipped_no_box, skipped_no_species, skipped_img_missing, skipped_json_err, skipped_img_err
            )

    LOGGER.info("Loaded %d labelled samples", len(samples))
    return samples

def build_coco(samples: List[Sample], output_dir: Path, copy_mode: str) -> None:
    splits = {
        "train": {"images": [], "annotations": []},
        "val": {"images": [], "annotations": []},
        "test": {"images": [], "annotations": []},
    }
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

# ---------------- main ----------------
def main() -> None:
    args = parse_args()
    logging.basicConfig(level=getattr(logging, args.log_level.upper(), logging.INFO),
                        format="%(levelname)s: %(message)s")

    raw_root: Path = args.raw_root
    output_dir: Path = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    # 1) 이미지 인덱스
    image_index = build_image_index(raw_root, args.image_ext)

    # 2) 샘플 로드(경로 기반 종명만 사용)
    samples = load_samples(raw_root=raw_root,
                           extensions=args.image_ext,
                           image_index=image_index,
                           limit=args.limit,
                           default_split=args.default_split)
    if not samples:
        LOGGER.error("No samples with bounding boxes were found. Please verify the raw directory structure.")
        return

    # 3) COCO 저장
    build_coco(samples=samples, output_dir=output_dir, copy_mode=args.copy_mode)
    LOGGER.info("COCO dataset ready at %s", output_dir)

if __name__ == "__main__":  # pragma: no cover
    main()
