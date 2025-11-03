import json
from pathlib import Path

import yaml

from src.data.convert_aihub_to_yolo import (
    assign_split,
    generate_yolo,
    load_class_mapping,
    load_coco,
)


def _create_image(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"FAKE_IMAGE")


def test_generate_yolo_from_coco(tmp_path: Path) -> None:
    annotations = {
        "images": [
            {"id": 1, "file_name": "img1.jpg", "width": 640, "height": 480, "split": "train"},
            {"id": 2, "file_name": "img2.jpg", "width": 640, "height": 480, "split": "val"},
        ],
        "annotations": [
            {"id": 10, "image_id": 1, "category_id": 5, "bbox": [100, 120, 200, 160]},
            {"id": 11, "image_id": 2, "category_id": 5, "bbox": [50, 60, 100, 80]},
        ],
        "categories": [
            {"id": 5, "name": "boar"},
        ],
    }
    annotations_path = tmp_path / "annotations.json"
    annotations_path.write_text(json.dumps(annotations), encoding="utf-8")

    images_root = tmp_path / "images_src"
    _create_image(images_root / "img1.jpg")
    _create_image(images_root / "img2.jpg")

    images, grouped_ann, categories = load_coco(annotations_path)
    assign_split(images, 0.9, 0.1, seed=123)
    class_map = load_class_mapping(None, categories)

    output_dir = tmp_path / "yolo"
    generate_yolo(
        images=images,
        grouped_ann=grouped_ann,
        categories=categories,
        images_root=images_root,
        output_dir=output_dir,
        class_map=class_map,
        symlink=False,
    )

    train_label = (output_dir / "labels" / "train" / "img1.txt").read_text(encoding="utf-8").strip()
    val_label = (output_dir / "labels" / "val" / "img2.txt").read_text(encoding="utf-8").strip()

    assert train_label.split()[0] == "0"  # first class becomes index 0
    assert val_label.split()[0] == "0"

    data_yaml = yaml.safe_load((output_dir / "data.yaml").read_text(encoding="utf-8"))
    assert data_yaml["train"] == "images/train"
    assert data_yaml["names"][0] == "boar"
