"""Real-time serving engine orchestrating detection -> pose -> tracking."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional

import numpy as np

from src.data.loaders import iter_video_frames
from src.features.preprocess import normalize, resize_frame
from src.models.base import DetectionModel, PoseModel, Tracker
from src.models.reid_head import SimpleReIDHead
from src.utils.structures import Detection, Pose, Track


@dataclass
class PipelineState:
    detections: Iterable[Detection]
    poses: Iterable[Pose]
    tracks: Iterable[Track]
    latency_ms: float


class PipelineEngine:
    """Main inference loop orchestrator."""

    def __init__(
        self,
        detector: DetectionModel,
        tracker: Tracker,
        *,
        pose_estimator: Optional[PoseModel] = None,
        embedder: Optional[SimpleReIDHead] = None,
        resize: Optional[tuple[int, int]] = None,
    ):
        self.detector = detector
        self.pose_estimator = pose_estimator
        self.tracker = tracker
        self.embedder = embedder
        self.resize = resize

    def run_on_video(self, path: str) -> Iterable[PipelineState]:
        """Yield pipeline state for each processed frame."""
        for frame in iter_video_frames(path):
            start_time = time.perf_counter()
            processed = self._preprocess(frame)
            det_output = self.detector.detect(processed)
            detections = det_output.detections
            poses = self._infer_pose(processed, detections)
            embeddings = self._compute_embeddings(processed, detections) if self.embedder else None
            tracks = self.tracker.update(detections=detections, poses=poses, embeddings=embeddings)
            latency_ms = (time.perf_counter() - start_time) * 1000.0
            yield PipelineState(
                detections=detections,
                poses=poses,
                tracks=tracks,
                latency_ms=latency_ms,
            )

    def _preprocess(self, frame: np.ndarray) -> np.ndarray:
        if self.resize is not None:
            frame = resize_frame(frame, self.resize)
        return normalize(frame)

    def _infer_pose(self, frame: np.ndarray, detections: Iterable[Detection]) -> Iterable[Pose]:
        if self.pose_estimator is None:
            return []
        return self.pose_estimator.infer(frame, list(detections))

    def _compute_embeddings(
        self, frame: np.ndarray, detections: Iterable[Detection]
    ) -> Optional[List[np.ndarray]]:
        if self.embedder is None:
            return None
        crops = []
        for det in detections:
            x1, y1, x2, y2 = det.box.astype(int)
            crop = frame[y1:y2, x1:x2]
            if crop.size == 0:
                continue
            crops.append(crop)
        if not crops:
            return None
        return list(self.embedder.embed(crops))
