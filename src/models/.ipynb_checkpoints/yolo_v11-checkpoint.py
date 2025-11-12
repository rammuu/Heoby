"""YOLOv11 detection wrapper."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional, Sequence

import numpy as np
import torch

from src.models.base import DetectionModel, DetectionOutput
from src.utils.structures import Detection

try:
    from ultralytics import YOLO
except ModuleNotFoundError:  # pragma: no cover - optional dependency
    YOLO = None


@dataclass
class YoloConfig:
    weights: str
    img_size: int
    conf: float
    iou: float
    max_det: int
    device: str = "cuda:0"
    half: bool = True
    classes: Optional[Iterable[int]] = None


class YoloV11Detector(DetectionModel):
    """Wrapper around the Ultralytics YOLOv11 API producing Detection objects."""

    def __init__(self, config: YoloConfig):
        if YOLO is None:
            raise ImportError("ultralytics package is required for YoloV11Detector")

        self.config = config
        weights_path = Path(config.weights)
        if not weights_path.exists():
            raise FileNotFoundError(f"YOLO weights not found: {weights_path}")

        self.model = YOLO(weights_path)
        self.model.to(config.device)
        if config.half and torch.cuda.is_available():
            self.model.model.half()

    def detect(self, frame: np.ndarray) -> DetectionOutput:
        """Run detection on a BGR frame and convert outputs to Detection dataclasses."""
        results = self.model(
            frame,
            imgsz=self.config.img_size,
            conf=self.config.conf,
            iou=self.config.iou,
            max_det=self.config.max_det,
            classes=list(self.config.classes) if self.config.classes is not None else None,
        )

        detections = to_detections(results)
        return DetectionOutput(detections=detections)


def to_detections(outputs: Sequence) -> List[Detection]:
    """Convert Ultralytics outputs to project Detection dataclasses."""
    detections: List[Detection] = []
    for result in outputs:
        for xyxy, conf, cls in zip(result.boxes.xyxy.cpu().numpy(), result.boxes.conf.cpu().numpy(), result.boxes.cls.cpu().numpy()):
            detections.append(Detection(box=xyxy.astype(np.float32), score=float(conf), cls=int(cls)))
    return detections
