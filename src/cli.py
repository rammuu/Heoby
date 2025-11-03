"""Command line interface for the Scarecrow project."""

from __future__ import annotations

from dataclasses import fields
from pathlib import Path
from typing import Any, Dict, Optional

import hydra
from omegaconf import DictConfig, OmegaConf

from src.utils.gpu import enforce_visible_gpu, get_local_cuda_device
from src.utils.metrics_logging import (
    append_detection_metrics,
    append_detection_metrics_from_dict,
    append_pose_metrics,
)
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
    gpu_index = str(cfg.runtime.get("gpu_index", "3"))
    enforce_visible_gpu(gpu_index)
    cfg.runtime.device = get_local_cuda_device()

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
    elif task == "train_detection":
        _run_detection_training(cfg, logger)
    elif task == "validate_detection":
        _run_detection_validation(cfg, logger)
    elif task == "train_pose":
        _run_pose_training(cfg, logger)
    elif task == "validate_pose":
        _run_pose_validation(cfg, logger)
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


def _run_detection_training(cfg: DictConfig, logger) -> None:
    detection_cfg = cfg.get("detection")
    if detection_cfg is None:
        raise ValueError("Detection configuration missing from Hydra config.")

    try:
        from ultralytics import YOLO
    except ModuleNotFoundError as exc:  # pragma: no cover - dependency optional
        raise ImportError("Ultralytics is required for detection training. Install via `pip install ultralytics`.") from exc

    data_yaml = detection_cfg.get("data_yaml")
    project = Path(detection_cfg.get("project", "experiments/runs/detect"))
    run_name = detection_cfg.get("run_name", "wildlife_run")
    imgsz = detection_cfg.get("imgsz", 640)
    epochs = detection_cfg.get("epochs", 50)
    batch = detection_cfg.get("batch", 16)
    model_weights = detection_cfg.get("model", "yolo11s.pt")
    metrics_file = Path(detection_cfg.get("metrics_file", project / run_name / "metrics.md"))

    project.mkdir(parents=True, exist_ok=True)
    model = YOLO(model_weights)
    logger.info("Starting YOLO training with data=%s, epochs=%s, batch=%s on device=%s", data_yaml, epochs, batch, cfg.runtime.device)
    model.train(
        data=data_yaml,
        imgsz=imgsz,
        epochs=epochs,
        batch=batch,
        device=cfg.runtime.device,
        project=str(project),
        name=run_name,
        exist_ok=True,
    )
    run_dir = project / run_name
    results_csv = run_dir / "results.csv"
    append_detection_metrics(
        results_csv=results_csv,
        metrics_path=metrics_file,
        checkpoint=str(Path("weights") / "best.pt"),
    )
    logger.info("Detection metrics appended to %s", metrics_file)


def _run_detection_validation(cfg: DictConfig, logger) -> None:
    detection_cfg = cfg.get("detection")
    if detection_cfg is None:
        raise ValueError("Detection configuration missing from Hydra config.")
    try:
        from ultralytics import YOLO
    except ModuleNotFoundError as exc:  # pragma: no cover - dependency optional
        raise ImportError("Ultralytics is required for detection validation. Install via `pip install ultralytics`.") from exc

    project = Path(detection_cfg.get("project", "experiments/runs/detect"))
    run_name = detection_cfg.get("run_name", "wildlife_run")
    checkpoint_name = detection_cfg.get("checkpoint", "best.pt")
    data_yaml = detection_cfg.get("data_yaml")
    metrics_file = Path(detection_cfg.get("metrics_file", project / run_name / "metrics.md"))

    checkpoint_path = project / run_name / "weights" / checkpoint_name
    if not checkpoint_path.exists():
        raise FileNotFoundError(f"Checkpoint not found at {checkpoint_path}")

    model = YOLO(str(checkpoint_path))
    logger.info("Validating YOLO checkpoint %s on %s", checkpoint_path, data_yaml)
    results = model.val(
        data=data_yaml,
        device=cfg.runtime.device,
        split="val",
    )
    metrics_dict = getattr(results, "results_dict", None)
    if metrics_dict is None:
        logger.warning("Ultralytics validation results did not expose `results_dict`; metrics will be read from results.csv.")
        run_dir = project / run_name
        append_detection_metrics(
            results_csv=run_dir / "results.csv",
            metrics_path=metrics_file,
            checkpoint=str(Path("weights") / checkpoint_name),
        )
    else:
        append_detection_metrics_from_dict(
            metrics_dict=metrics_dict,
            metrics_path=metrics_file,
            checkpoint=str(Path("weights") / checkpoint_name),
        )
    logger.info("Detection validation metrics appended to %s", metrics_file)


def _run_pose_training(cfg: DictConfig, logger) -> None:
    pose_cfg = cfg.get("pose")
    if pose_cfg is None:
        raise ValueError("Pose configuration missing from Hydra config.")

    config_path = Path(pose_cfg.get("config_path"))
    work_dir = Path(pose_cfg.get("work_dir", "experiments/runs/pose/rtmpose_run"))
    command = [
        "python",
        "tools/train.py",
        str(config_path),
        "--work-dir",
        str(work_dir),
    ]
    if not config_path.exists():
        raise FileNotFoundError(
            f"MMPose config not found at {config_path}. Ensure configs are available before training."
        )
    logger.info("Launching MMPose training via: %s", " ".join(command))
    work_dir.mkdir(parents=True, exist_ok=True)
    import subprocess

    subprocess.run(command, check=True)


def _run_pose_validation(cfg: DictConfig, logger) -> None:
    pose_cfg = cfg.get("pose")
    if pose_cfg is None:
        raise ValueError("Pose configuration missing from Hydra config.")
    config_path = Path(pose_cfg.get("config_path"))
    work_dir = Path(pose_cfg.get("work_dir", "experiments/runs/pose/rtmpose_run"))
    checkpoint_name = pose_cfg.get("checkpoint_name", "best.pth")
    metrics_json = Path(pose_cfg.get("val_metrics_json", work_dir / "val_metrics.json"))
    checkpoint_path = work_dir / checkpoint_name

    if not checkpoint_path.exists():
        raise FileNotFoundError(f"Pose checkpoint not found at {checkpoint_path}")
    command = [
        "python",
        "tools/test.py",
        str(config_path),
        str(checkpoint_path),
        "--json-out",
        str(metrics_json),
    ]
    logger.info("Launching MMPose validation via: %s", " ".join(command))
    import subprocess

    subprocess.run(command, check=True)
    append_pose_metrics(
        metrics_json=metrics_json,
        metrics_path=Path(pose_cfg.get("metrics_file", work_dir / "metrics.md")),
        checkpoint=checkpoint_name,
    )


if __name__ == "__main__":
    main()
