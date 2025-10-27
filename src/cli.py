"""Command line interface for the Scarecrow project."""

from __future__ import annotations

from dataclasses import fields
from pathlib import Path
from typing import Any, Dict, Optional

import hydra
from omegaconf import DictConfig, OmegaConf

from src.models.reid_head import ReIDConfig, SimpleReIDHead
from src.models.rtm_pose import RTMPoseConfig, RTMPoseEstimator
from src.models.tracker_hsort import HybridSORTTracker, TrackerConfig
from src.models.yolo_v11 import YoloConfig, YoloV11Detector
from src.serving.actuator import NullActuator, dispatch_events
from src.serving.engine import PipelineEngine
from src.serving.postprocess import PostprocessConfig, evaluate_events
from src.training.loop import TrainingConfig, train
from src.utils.logging import configure_logging, get_logger
from src.utils.structures import Detection, Track


def _dataclass_from_cfg(cls, cfg: DictConfig) -> Any:
    cfg_dict: Dict[str, Any] = dict(OmegaConf.to_container(cfg, resolve=True))
    params = {f.name: cfg_dict[f.name] for f in fields(cls) if f.name in cfg_dict}
    return cls(**params)


def _resolve_optional(cfg: Optional[DictConfig]) -> Optional[DictConfig]:
    return cfg if cfg is not None and cfg != {} else None


@hydra.main(version_base=None, config_path="config", config_name="pipeline")
def main(cfg: DictConfig) -> None:
    """Hydra-enabled CLI. Use overrides like `python -m src.cli task=train runtime.device=cuda:1`."""
    runtime_cfg = cfg.get("runtime", {})
    logging_cfg = runtime_cfg.get("logging", {})
    configure_logging(
        level=logging_cfg.get("level", "INFO"),
        rich_tracebacks=bool(logging_cfg.get("rich_tracebacks", True)),
    )
    logger = get_logger(__name__)

    task = cfg.get("task", "infer")
    logger.info("Starting task: %s", task)

    if task == "train":
        _run_training(cfg, logger)
    elif task == "evaluate":
        _run_evaluation(cfg, logger)
    elif task in {"infer", "serve"}:
        _run_serving(cfg, logger)
    else:
        raise ValueError(f"Unknown task '{task}'")


def _run_serving(cfg: DictConfig, logger) -> None:
    detector_cfg = _dataclass_from_cfg(YoloConfig, cfg.model)
    detector = YoloV11Detector(detector_cfg)

    pose_cfg = _resolve_optional(cfg.model.get("pose"))
    pose_estimator = RTMPoseEstimator(_dataclass_from_cfg(RTMPoseConfig, pose_cfg)) if pose_cfg and cfg.pipeline.enable_pose else None

    tracker_cfg = _dataclass_from_cfg(TrackerConfig, cfg.model.get("tracker"))
    tracker = HybridSORTTracker(tracker_cfg)

    embedder_cfg_node = _resolve_optional(cfg.get("reid"))
    embedder = None
    if cfg.pipeline.enable_reid and embedder_cfg_node is not None:
        embedder_cfg = _dataclass_from_cfg(ReIDConfig, embedder_cfg_node)
        embedder = SimpleReIDHead(embedder_cfg)

    engine = PipelineEngine(
        detector=detector,
        tracker=tracker,
        pose_estimator=pose_estimator,
        embedder=embedder,
        resize=tuple(cfg.runtime.get("resize")) if "resize" in cfg.runtime else None,
    )

    post_cfg = _dataclass_from_cfg(PostprocessConfig, cfg.pipeline.postprocess)
    actuator = NullActuator()
    source = cfg.runtime.get("input_source")
    if source is None:
        raise ValueError("runtime.input_source must be specified for serving/infer tasks")

    for state in engine.run_on_video(Path(source)):
        events = evaluate_events(state.tracks, state.poses, post_cfg)
        if cfg.pipeline.enable_actuator:
            dispatch_events(events, actuator)
        logger.info(
            "Frame processed: det=%d pose=%d tracks=%d latency=%.2fms",
            len(state.detections),
            len(state.poses),
            len(state.tracks),
            state.latency_ms,
        )


def _run_training(cfg: DictConfig, logger) -> None:
    training_node = cfg.get("training", {})
    train_cfg = TrainingConfig(
        epochs=training_node.get("epochs", 1),
        learning_rate=training_node.get("learning_rate", 1e-3),
        weight_decay=training_node.get("weight_decay", 1e-4),
        grad_clip=training_node.get("grad_clip"),
    )
    logger.warning("Training loop is a stub. Configure PyTorch Lightning or custom Trainer before use.")
    logger.debug("Suggested training config: %s", train_cfg)
    # Add real model/data/optimizer before calling train()


def _run_evaluation(cfg: DictConfig, logger) -> None:
    logger.warning("Evaluation pipeline is a stub. Implement benchmark harness and metrics aggregation.")
    detections: list[Detection] = []
    tracks: list[Track] = []
    logger.info("mAP=%.3f HOTA=%.3f", 0.0, 0.0)


if __name__ == "__main__":
    main()
