"""Simplified ByteTrack-style tracker for fallback."""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from typing import List, Optional

from src.common.utils.geometry import iou


@dataclass
class Track:
    track_id: int
    bbox: List[float]
    score: float
    age: int = 0
    hits: int = 1


@dataclass
class ByteTrackConfig:
    max_age: int = 30
    iou_thresh: float = 0.3
    min_hits: int = 3


class ByteTrack:
    def __init__(self, config: Optional[ByteTrackConfig] = None):
        self.config = config or ByteTrackConfig()
        self._next_id = itertools.count(1)
        self.tracks: List[Track] = []

    def update(self, detections: List[dict]) -> List[Track]:
        """Update tracker with detection dicts containing `bbox` and `score`."""
        matched = set()
        detections_sorted = sorted(detections, key=lambda d: d.get("score", 0), reverse=True)
        for det in detections_sorted:
            best_track = None
            best_iou = self.config.iou_thresh
            for track in self.tracks:
                current_iou = iou(track.bbox, det["bbox"])
                if current_iou > best_iou:
                    best_iou = current_iou
                    best_track = track
            if best_track:
                best_track.bbox = det["bbox"]
                best_track.score = det.get("score", best_track.score)
                best_track.hits += 1
                best_track.age = 0
                matched.add(best_track.track_id)
            else:
                track = Track(track_id=next(self._next_id), bbox=det["bbox"], score=det.get("score", 0.0))
                self.tracks.append(track)

        for track in self.tracks:
            if track.track_id not in matched:
                track.age += 1

        self.tracks = [
            track
            for track in self.tracks
            if track.age <= self.config.max_age and (track.hits >= self.config.min_hits or track.age == 0)
        ]
        return self.tracks.copy()
