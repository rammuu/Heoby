"""Utilities for converting AI Hub-style COCO annotations to Ultralytics YOLO format.

The AI Hub wildlife dataset ships images plus a COCO-like JSON file containing
``images`` / ``annotations`` / ``categories`` entries. This script reshapes that asset into the
Ultralytics directory layout:

```
output/
  images/{train,val,test}/*.jpg
  labels/{train,val,test}/*.txt
  data.yaml
```

Each label file stores lines in the format: ``<class> <x_center> <y_center> <width> <height>``
with coordinates normalised by the image width/height.

Usage:
    python -m src.data.convert_aihub_to_yolo \
        --annotations data/raw/aihub/annotations.json \
        --images-root data/raw/aihub/images \
        --output-dir data/processed/wildlife_yolo \
        --train-ratio 0.9 \
        --val-ratio 0.1 \
        --seed 42
"""

from __future__ import annotations

import argparse
import json
import random
import shutil
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, MutableMapping, Sequence


@dataclass
class Annotation:
    image_id: int
    category_id: int
    bbox: Sequence[float]  # [x, y, width, height]


@dataclass
class ImageInfo:
    image_id: int
    file_name: str
    width: int
    height: int
    split: str | None = None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Convert AI Hub COCO annotations to YOLO format.")
    parser.add_argument("--annotations", type=Path, required=True, help="Path to COCO JSON annotations.")
    parser.add_argument("--images-root", type=Path, required=True, help="Directory containing source images.")
    parser.add_argument("--output-dir", type=Path, required=True, help="Destination directory for YOLO data.")
    parser.add_argument(
        "--train-ratio",
        type=float,
        default=0.9,
        help="Train split ratio when annotations are not pre-labelled with 'split'.",
    )
    parser.add_argument(
        "--val-ratio",
        type=float,
        default=0.1,
        help="Validation split ratio (remaining images fall into the test split).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed when generating splits.",
    )
    parser.add_argument(
        "--use-symlink",
        action="store_true",
        help="Symlink images instead of copying them to the YOLO images directory.",
    )
    parser.add_argument(
        "--dataset-name",
        type=str,
        default="wildlife_yolo",
        help="Dataset name stored inside the generated data.yaml.",
    )
    parser.add_argument(
        "--class-map",
        type=Path,
        help="Optional path to a YAML/JSON mapping from source category_id to contiguous indices.",
    )
    return parser.parse_args()


def load_class_mapping(path: Path | None, categories: List[MutableMapping]) -> Dict[int, int]:
    """Return a mapping from raw category_id to contiguous YOLO indices."""
    if path is None:
        # default: sort categories by id
        sorted_cats = sorted(categories, key=lambda c: c["id"])
        return {cat["id"]: idx for idx, cat in enumerate(sorted_cats)}

    content = path.read_text(encoding="utf-8")
    if path.suffix in {".yaml", ".yml"}:
        try:
            import yaml  # type: ignore
        except ModuleNotFoundError as exc:  # pragma: no cover - optional dependency
            raise ImportError("PyYAML is required to parse YAML class maps.") from exc
        data = yaml.safe_load(content)
    else:
        data = json.loads(content)
    if not isinstance(data, dict):
        raise ValueError("Class map must be a mapping.")
    return {int(k): int(v) for k, v in data.items()}


def load_coco(annotations_path: Path) -> tuple[Dict[int, ImageInfo], Dict[int, List[Annotation]], List[MutableMapping]]:
    data = json.loads(annotations_path.read_text(encoding="utf-8"))
    images = {
        item["id"]: ImageInfo(
            image_id=item["id"],
            file_name=item["file_name"],
            width=item["width"],
            height=item["height"],
            split=item.get("split"),
        )
        for item in data.get("images", [])
    }
    grouped_ann: Dict[int, List[Annotation]] = defaultdict(list)
    for ann in data.get("annotations", []):
        grouped_ann[ann["image_id"]].append(Annotation(image_id=ann["image_id"], category_id=ann["category_id"], bbox=ann["bbox"]))
    categories = data.get("categories", [])
    return images, grouped_ann, categories


def assign_split(images: Dict[int, ImageInfo], train_ratio: float, val_ratio: float, seed: int) -> None:
    if all(img.split for img in images.values()):
        return
    rnd = random.Random(seed)
    image_list = list(images.values())
    rnd.shuffle(image_list)
    total = len(image_list)
    train_cut = int(total * train_ratio)
    val_cut = train_cut + int(total * val_ratio)
    for idx, info in enumerate(image_list):
        if idx < train_cut:
            info.split = "train"
        elif idx < val_cut:
            info.split = "val"
        else:
            info.split = "test"


def ensure_directories(base_dir: Path, subsets: Iterable[str]) -> None:
    for subset in subsets:
        (base_dir / "images" / subset).mkdir(parents=True, exist_ok=True)
        (base_dir / "labels" / subset).mkdir(parents=True, exist_ok=True)


def normalise_bbox(bbox: Sequence[float], width: int, height: int) -> tuple[float, float, float, float]:
    x, y, w, h = bbox
    x_center = (x + w / 2) / width
    y_center = (y + h / 2) / height
    return x_center, y_center, w / width, h / height


def copy_image(src: Path, dst: Path, symlink: bool) -> None:
    if symlink:
        if dst.exists():
            dst.unlink()
        dst.symlink_to(src)
    else:
        shutil.copy2(src, dst)


def write_label_file(label_path: Path, rows: Iterable[str]) -> None:
    label_path.parent.mkdir(parents=True, exist_ok=True)
    label_path.write_text("\n".join(rows) + ("\n" if rows else ""), encoding="utf-8")


def generate_yolo(
    images: Dict[int, ImageInfo],
    grouped_ann: Dict[int, List[Annotation]],
    categories: List[MutableMapping],
    images_root: Path,
    output_dir: Path,
    class_map: Dict[int, int],
    symlink: bool = False,
) -> None:
    ensure_directories(output_dir, {"train", "val", "test"})
    names = {}
    for cat in categories:
        source_id = cat["id"]
        if source_id in class_map:
            names[class_map[source_id]] = cat.get("name", str(source_id))

    for info in images.values():
        subset = info.split or "train"
        image_src = images_root / info.file_name
        if not image_src.exists():
            raise FileNotFoundError(f"Image '{image_src}' not found.")
        image_dst = output_dir / "images" / subset / Path(info.file_name).name
        copy_image(image_src, image_dst, symlink)

        labels = []
        for ann in grouped_ann.get(info.image_id, []):
            if ann.category_id not in class_map:
                continue
            class_id = class_map[ann.category_id]
            x_center, y_center, w_norm, h_norm = normalise_bbox(ann.bbox, info.width, info.height)
            labels.append(f"{class_id} {x_center:.6f} {y_center:.6f} {w_norm:.6f} {h_norm:.6f}")

        label_path = output_dir / "labels" / subset / (Path(info.file_name).stem + ".txt")
        write_label_file(label_path, labels)

    create_data_yaml(output_dir, names)


def create_data_yaml(output_dir: Path, names: Dict[int, str]) -> None:
    import yaml  # type: ignore

    data_yaml = {
        "path": str(output_dir.resolve()),
        "train": "images/train",
        "val": "images/val",
        "test": "images/test",
        "names": {int(k): v for k, v in sorted(names.items())},
    }
    yaml_path = output_dir / "data.yaml"
    yaml_path.write_text(yaml.safe_dump(data_yaml, sort_keys=True, allow_unicode=True), encoding="utf-8")


def main() -> None:
    args = parse_args()
    images, grouped_ann, categories = load_coco(args.annotations)
    assign_split(images, args.train_ratio, args.val_ratio, args.seed)
    class_map = load_class_mapping(args.class_map, categories)
    generate_yolo(
        images=images,
        grouped_ann=grouped_ann,
        categories=categories,
        images_root=args.images_root,
        output_dir=args.output_dir,
        class_map=class_map,
        symlink=args.use_symlink,
    )
    print(f"Conversion complete. YOLO dataset stored at: {args.output_dir}")


if __name__ == "__main__":  # pragma: no cover
    main()
