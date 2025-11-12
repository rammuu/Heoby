"""Base classes for detection, pose, and tracking modules."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Optional, Sequence

import numpy as np

from src.utils.structures import Detection, Pose, Track


@dataclass
class DetectionOutput:
    detections: List[Detection]


class DetectionModel:
    """Abstract interface for detection backends."""

    def detect(self, frame: np.ndarray) -> DetectionOutput:  # pragma: no cover - interface
        raise NotImplementedError


class PoseModel:
    """Abstract interface for pose estimators."""

    def infer(self, frame: np.ndarray, detections: Sequence[Detection]) -> List[Pose]:  # pragma: no cover - interface
        raise NotImplementedError


class Tracker:
    """Abstract interface for multi-object trackers."""

    def update(
        self,
        detections: Sequence[Detection],
        poses: Optional[Sequence[Pose]] = None,
        embeddings: Optional[Iterable[np.ndarray]] = None,
    ) -> List[Track]:  # pragma: no cover - interface
        raise NotImplementedError
