"""RTMPose wrapper for keypoint inference."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Sequence

import numpy as np

from src.models.base import PoseModel
from src.utils.structures import Detection, Pose

try:
    from mmpose.apis import inference_topdown, init_model
    from mmpose.structures import merge_data_samples
except ModuleNotFoundError:  # pragma: no cover - optional dependency
    inference_topdown = None
    init_model = None
    merge_data_samples = None


@dataclass
class RTMPoseConfig:
    weights: str
    input_size: Iterable[int]
    flip_test: bool = False
    oks_thr: float = 0.7
    device: str = "cuda:0"
    max_instances: int = 50


class RTMPoseEstimator(PoseModel):
    """Wrapper around the MMDetection RTMPose APIs."""

    def __init__(self, config: RTMPoseConfig):
        if init_model is None or inference_topdown is None:
            raise ImportError("mmpose is required for RTMPoseEstimator")

        config_path = Path(config.weights).with_suffix(".py")
        if not config_path.exists():
            raise FileNotFoundError(
                f"Expected RTMPose config at {config_path}; ensure MMEngine config is present."
            )

        if not Path(config.weights).exists():
            raise FileNotFoundError(f"RTMPose checkpoint not found: {config.weights}")

        self.config = config
        self.model = init_model(config_path, config.weights, device=config.device)

    def infer(self, frame: np.ndarray, detections: Sequence[Detection]) -> List[Pose]:
        """Run top-down pose estimation on detection crops."""
        if not detections:
            return []

        bbox_inputs = [
            {
                "bbox": det.box.astype(np.float32),
                "score": float(det.score),
                "class": det.cls,
            }
            for det in detections[: self.config.max_instances]
        ]

        samples = inference_topdown(
            self.model,
            frame[..., ::-1],  # convert BGR to RGB
            bbox_inputs,
            bbox_format="xyxy",
        )
        merged = merge_data_samples(samples)
        poses: List[Pose] = []
        for det, sample in zip(detections, merged.pred_instances):
            keypoints = sample.keypoints.astype(np.float32)
            poses.append(Pose(keypoints=keypoints, detection_id=id(det)))
        return poses
