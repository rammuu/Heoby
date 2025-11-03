import json
from pathlib import Path

import numpy as np
import cv2

from src.data.prepare_aihub_wildlife import build_coco, load_samples


def _fake_image(path: Path, width: int = 100, height: int = 80) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img = np.zeros((height, width, 3), dtype=np.uint8)
    cv2.imwrite(str(path), img)


def test_prepare_aihub_wildlife(tmp_path: Path) -> None:
    raw_root = tmp_path / "raw"
    json_dir = raw_root / "1.Training" / "라벨링데이터"
    image_dir = raw_root / "1.Training" / "원천데이터"
    json_dir.mkdir(parents=True)
    image_dir.mkdir(parents=True)

    json_path = json_dir / "sample.001.json"
    image_path = image_dir / "sample.001.jpg"
    _fake_image(image_path, width=640, height=480)

    annotations = {
        "annotations": [
            {"class": "deer", "bbox": {"x": 10, "y": 20, "w": 100, "h": 120}},
        ],
    }
    json_path.write_text(json.dumps(annotations), encoding="utf-8")

    samples = load_samples(raw_root=raw_root, extensions=[".jpg"], default_split="train")
    assert samples and samples[0].split == "train"

    output_dir = tmp_path / "processed"
    build_coco(samples=samples, output_dir=output_dir, copy_mode="copy")

    train_json = output_dir / "annotations" / "train.json"
    assert train_json.exists()
    coco = json.loads(train_json.read_text(encoding="utf-8"))
    assert coco["annotations"][0]["category_id"] == 1
    copied_image = output_dir / "images" / "train" / image_path.name
    assert copied_image.exists()
