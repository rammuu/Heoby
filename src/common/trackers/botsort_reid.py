"""Simplified BoT-SORT implementation with optional ReID embeddings."""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from typing import List, Optional

import numpy as np

from src.common.utils.geometry import cosine_distance, iou
from src.common.reid.embedder import ReIDEmbedder, EmbedderConfig


@dataclass
class BotSortConfig:
    max_age: int = 30
    iou_thresh: float = 0.3
    lambda_motion: float = 0.7
    cosine_thresh: float = 0.4
    embed_every_k: int = 3
    reid_weights: Optional[str] = None


@dataclass
class BotTrack:
    track_id: int
    bbox: List[float]
    score: float
    age: int = 0
    hits: int = 1
    embedding: Optional[np.ndarray] = None
    last_embed_frame: int = 0


class BotSortReID:
    def __init__(self, config: Optional[BotSortConfig] = None):
        self.config = config or BotSortConfig()
        self._next_id = itertools.count(1)
        self.tracks: List[BotTrack] = []
        self.embedder = ReIDEmbedder(EmbedderConfig(weights=self.config.reid_weights)) if self.config.reid_weights else None
        self.frame_count = 0

    def _association_cost(self, track: BotTrack, det_bbox: List[float], det_emb: Optional[np.ndarray]) -> float:
        motion_cost = 1.0 - iou(track.bbox, det_bbox)
        if track.embedding is not None and det_emb is not None:
            reid_cost = cosine_distance(track.embedding, det_emb)
        else:
            reid_cost = 1.0
        return self.config.lambda_motion * motion_cost + (1 - self.config.lambda_motion) * reid_cost

    def _extract_embeddings(self, detections: List[dict]) -> List[Optional[np.ndarray]]:
        if self.embedder is None:
            return [None] * len(detections)
        crops = []
        for det in detections:
            crop = det.get("crop")
            crops.append(crop)
        embeddings = self.embedder.embed(crops)
        if len(embeddings) != len(detections):
            embeddings.extend([None] * (len(detections) - len(embeddings)))
        return embeddings

    def update(self, detections: List[dict]) -> List[BotTrack]:
        self.frame_count += 1
        embeddings = self._extract_embeddings(detections)
        assigned = set()
        for det, det_emb in zip(detections, embeddings):
            best_track = None
            best_cost = float("inf")
            for track in self.tracks:
                if iou(track.bbox, det["bbox"]) < self.config.iou_thresh:
                    continue
                cost = self._association_cost(track, det["bbox"], det_emb)
                if cost < best_cost:
                    best_cost = cost
                    best_track = track
            if best_track and best_cost < 1.0:
                best_track.bbox = det["bbox"]
                best_track.score = det.get("score", best_track.score)
                best_track.hits += 1
                best_track.age = 0
                if det_emb is not None:
                    best_track.embedding = np.asarray(det_emb)
                assigned.add(best_track.track_id)
            else:
                track = BotTrack(
                    track_id=next(self._next_id),
                    bbox=det["bbox"],
                    score=det.get("score", 0.0),
                    embedding=np.asarray(det_emb) if det_emb is not None else None,
                )
                self.tracks.append(track)

        for track in self.tracks:
            if track.track_id not in assigned:
                track.age += 1

        self.tracks = [track for track in self.tracks if track.age <= self.config.max_age]
        return self.tracks.copy()
