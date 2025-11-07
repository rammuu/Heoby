"""Ultralytics YOLOv12 wrapper restricted to person detections."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

import numpy as np

try:
    from ultralytics import YOLO
except ModuleNotFoundError:  # pragma: no cover
    YOLO = None


@dataclass
class DetectorConfig:
    weights: str = "yolov12n.pt"
    conf: float = 0.3
    iou: float = 0.5
    img_size: int = 640
    device: str = "cuda:0"
    half: bool = True
    classes: Optional[List[int]] = None  # default = person idx


class YOLO12Detector:
    def __init__(self, config: DetectorConfig):
        if YOLO is None:
            raise ImportError("Ultralytics package is required for YOLO12Detector.")
        self.config = config
        self.model = YOLO(config.weights)
        if config.classes is None:
            # assuming class 0 = person
            self.classes = [0]
        else:
            self.classes = config.classes

    def detect(self, frame: np.ndarray) -> List[dict]:
        """Run inference on a single frame and return detections."""
        results = self.model(
            frame,
            imgsz=self.config.img_size,
            conf=self.config.conf,
            iou=self.config.iou,
            classes=self.classes,
            device=self.config.device,
            half=self.config.half,
        )
        detections: List[dict] = []
        for result in results:
            boxes = result.boxes.xyxy.cpu().numpy()
            scores = result.boxes.conf.cpu().numpy()
            classes = result.boxes.cls.cpu().numpy()
            for xyxy, score, cls in zip(boxes, scores, classes):
                detections.append(
                    {
                        "bbox": xyxy.tolist(),
                        "score": float(score),
                        "class_id": int(cls),
                    }
                )
        return detections
