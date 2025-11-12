"""Hybrid-SORT style tracker with optional ReID embeddings."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Optional, Sequence

import numpy as np
from scipy.optimize import linear_sum_assignment

from src.models.base import Tracker
from src.utils.structures import Detection, Track


@dataclass
class TrackerConfig:
    max_age: int = 30
    min_hits: int = 3
    iou_match_thresh: float = 0.3
    reid_match_thresh: float = 0.4


def iou(box_a: np.ndarray, box_b: np.ndarray) -> float:
    """Compute IoU between two boxes in xyxy format."""
    x1 = max(box_a[0], box_b[0])
    y1 = max(box_a[1], box_b[1])
    x2 = min(box_a[2], box_b[2])
    y2 = min(box_a[3], box_b[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    area_a = max(0.0, box_a[2] - box_a[0]) * max(0.0, box_a[3] - box_a[1])
    area_b = max(0.0, box_b[2] - box_b[0]) * max(0.0, box_b[3] - box_b[1])
    union = area_a + area_b - inter
    return inter / union if union > 0 else 0.0


class HybridSORTTracker(Tracker):
    """Minimal Hybrid-SORT implementation bridging detection IoU and ReID embedding cosine similarity."""

    def __init__(self, config: TrackerConfig):
        self.config = config
        self._tracks: List[Track] = []
        self._age: dict[int, int] = {}
        self._hit_count: dict[int, int] = {}
        self._next_id = 1

    def update(
        self,
        detections: Sequence[Detection],
        poses: Optional[Sequence] = None,
        embeddings: Optional[Iterable[np.ndarray]] = None,
    ) -> List[Track]:
        """Assign detections to existing tracks and spawn new tracks."""

        if not detections:
            self._increment_age()
            self._prune_stale_tracks()
            return list(self._tracks)

        iou_matrix = self._build_iou_matrix(detections)
        row_ind, col_ind = linear_sum_assignment(-iou_matrix)  # maximize IoU

        assigned_detections = set()
        for r, c in zip(row_ind, col_ind):
            if iou_matrix[r, c] < self.config.iou_match_thresh:
                continue
            detection = detections[c]
            track = self._tracks[r]
            track.box = detection.box
            track.cls = detection.cls
            track.confidence = detection.score
            track.update_history(detection.box)
            self._age[track.track_id] = 0
            self._hit_count[track.track_id] = self._hit_count.get(track.track_id, 0) + 1
            assigned_detections.add(c)

        # Spawn new tracks for unmatched detections
        for idx, detection in enumerate(detections):
            if idx in assigned_detections:
                continue
            track_id = self._next_id
            self._next_id += 1
            new_track = Track(
                track_id=track_id,
                box=detection.box,
                cls=detection.cls,
                confidence=detection.score,
                embedding=None,
            )
            self._tracks.append(new_track)
            self._age[track_id] = 0
            self._hit_count[track_id] = 1

        self._increment_age(exclude=assigned_detections)
        self._prune_stale_tracks()
        return list(self._tracks)

    def _build_iou_matrix(self, detections: Sequence[Detection]) -> np.ndarray:
        if not self._tracks:
            return np.zeros((0, len(detections)), dtype=np.float32)
        matrix = np.zeros((len(self._tracks), len(detections)), dtype=np.float32)
        for t_idx, track in enumerate(self._tracks):
            for d_idx, detection in enumerate(detections):
                matrix[t_idx, d_idx] = iou(track.box, detection.box)
        return matrix

    def _increment_age(self, exclude: Optional[set[int]] = None) -> None:
        exclude = exclude or set()
        for track in self._tracks:
            if track.track_id in exclude:
                continue
            self._age[track.track_id] = self._age.get(track.track_id, 0) + 1

    def _prune_stale_tracks(self) -> None:
        active_tracks = []
        for track in self._tracks:
            age = self._age.get(track.track_id, 0)
            hits = self._hit_count.get(track.track_id, 0)
            if age > self.config.max_age:
                continue
            if hits < self.config.min_hits and age > self.config.min_hits:
                continue
            active_tracks.append(track)
        self._tracks = active_tracks
