"""Project-wide data structures and DTOs."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

import numpy as np


@dataclass(slots=True)
class Detection:
    """Bounding box detection produced by the detector stage."""

    box: np.ndarray  # shape (4,) xyxy
    score: float
    cls: int

    def __post_init__(self) -> None:
        if self.box.shape != (4,):
            raise ValueError("Detection.box must be of shape (4,)")


@dataclass(slots=True)
class Pose:
    """Pose estimation output aligned with detection boxes."""

    keypoints: np.ndarray  # shape (K, 3)
    detection_id: Optional[int] = None

    def __post_init__(self) -> None:
        if self.keypoints.ndim != 2 or self.keypoints.shape[1] != 3:
            raise ValueError("Pose.keypoints must have shape (K,3)")


@dataclass(slots=True)
class Track:
    """Tracking state for a unique object in the scene."""

    track_id: int
    box: np.ndarray  # shape (4,) xyxy
    cls: int
    confidence: float
    embedding: Optional[np.ndarray] = None  # shape (D,)
    history: List[np.ndarray] = field(default_factory=list)

    def update_history(self, new_box: np.ndarray) -> None:
        """Append a new box to the history for downstream analytics."""
        if new_box.shape != (4,):
            raise ValueError("Track history boxes must have shape (4,)")
        self.history.append(new_box.copy())
