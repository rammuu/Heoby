#!/usr/bin/env python3

"""
yolo12.py
---------
Helper CLI for training, validation, prediction, and export using Ultralytics YOLOv12.

Requires:
- `pip install ultralytics`  (v8.3.78 or newer recommended)
- A valid YOLO data.yaml for training/validation

Examples:

# Train YOLOv12-small on your dataset
python yolo12.py train --data /path/to/data.yaml --size s --epochs 100 --imgsz 640 --batch 16 --device 0 --project runs/falldown --name y12s_v1

# Resume training from last checkpoint
python yolo12.py train --resume runs/falldown/y12s_v1/weights/last.pt

# Validate a trained model
python yolo12.py val --weights runs/falldown/y12s_v1/weights/best.pt --data /path/to/data.yaml --imgsz 640 --batch 16

# Predict on images or a video
python yolo12.py predict --weights runs/falldown/y12s_v1/weights/best.pt --source /path/to/images_or_video --device 0 --save --conf 0.25

# Export to ONNX
python yolo12.py export --weights runs/falldown/y12s_v1/weights/best.pt --format onnx --imgsz 640
"""
from __future__ import annotations

import argparse
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Sequence

import numpy as np

# Try to import ultralytics.
try:
    from ultralytics import YOLO
except Exception as e:
    print(
        "[ERROR] Ultralytics is not installed or failed to import. Run: pip install ultralytics"
    )
    print(e)
    sys.exit(1)


def resolve_weights_from_size(size: str) -> str:
    size = size.lower().strip()
    valid = {"n", "s", "m", "l", "x"}
    if size not in valid:
        raise ValueError(f"Invalid size '{size}'. Choose from {sorted(valid)}")
    return f"yolo12{size}.pt"


def cmd_train(args: argparse.Namespace) -> None:
    if args.resume:
        # Resume path given via --resume
        weights = args.resume
        model = YOLO(weights)
        print(f"[INFO] Resuming training from: {weights}")
        r = model.train(
            data=args.data if args.data else None,
            epochs=args.epochs,
            imgsz=args.imgsz,
            batch=args.batch,
            device=args.device,
            project=args.project,
            name=args.name,
            workers=args.workers,
            close_mosaic=args.close_mosaic,
            seed=args.seed,
            patience=args.patience,
            optimizer=args.optimizer,
            lr0=args.lr0,
            lrf=args.lrf,
            degrees=args.degrees,
            hsv_h=args.hsv_h,
            hsv_s=args.hsv_s,
            hsv_v=args.hsv_v,
            mosaic=not args.no_mosaic,
            cos_lr=args.cos_lr,
            save_period=args.save_period,
            pretrained=True,
        )
        print(r)
        return

    # Fresh training
    if args.weights:
        weights = args.weights
    else:
        weights = resolve_weights_from_size(args.size)
    print(f"[INFO] Using weights: {weights}")
    model = YOLO(weights)

    r = model.train(
        data=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        project=args.project,
        name=args.name,
        workers=args.workers,
        close_mosaic=args.close_mosaic,
        seed=args.seed,
        patience=args.patience,
        optimizer=args.optimizer,
        lr0=args.lr0,
        lrf=args.lrf,
        degrees=args.degrees,
        hsv_h=args.hsv_h,
        hsv_s=args.hsv_s,
        hsv_v=args.hsv_v,
        mosaic=not args.no_mosaic,
        cos_lr=args.cos_lr,
        save_period=args.save_period,
        pretrained=True,
    )
    print(r)


def cmd_val(args: argparse.Namespace) -> None:
    model = YOLO(args.weights)
    r = model.val(
        data=args.data,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        project=args.project,
        name=args.name,
        workers=args.workers,
        conf=args.conf,
        iou=args.iou,
    )
    print(r)


def cmd_predict(args: argparse.Namespace) -> None:
    model = YOLO(args.weights)
    r = model.predict(
        source=args.source,
        imgsz=args.imgsz,
        device=args.device,
        conf=args.conf,
        iou=args.iou,
        save=args.save,
        save_txt=args.save_txt,
        save_conf=args.save_conf,
        project=args.project,
        name=args.name,
        stream=False,
        show=False,
        vid_stride=args.vid_stride,
        max_det=args.max_det,
    )
    print(r)


def cmd_export(args: argparse.Namespace) -> None:
    model = YOLO(args.weights)
    fmt = args.format.lower()
    r = model.export(
        format=fmt,
        imgsz=args.imgsz,
        dynamic=args.dynamic,
        simplify=args.simplify,
        half=args.half,
        int8=args.int8,
        device=args.device,
    )
    print(r)


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        description="YOLOv12 helper CLI (train/val/predict/export)."
    )
    sub = ap.add_subparsers(dest="cmd", required=True)

    # Common defaults
    default_project = "runs"
    default_name = "exp"

    # train
    ap_train = sub.add_parser(
        "train", help="Train a new model or resume training."
    )
    ap_train.add_argument(
        "--data",
        type=str,
        help="Path to data.yaml (required for fresh training).",
    )
    ap_train.add_argument(
        "--weights",
        type=str,
        default=None,
        help="Start from custom weights path (otherwise --size is used).",
    )
    ap_train.add_argument(
        "--size",
        type=str,
        default="s",
        help="Model size: n/s/m/l/x (ignored if --weights specified).",
    )
    ap_train.add_argument("--epochs", type=int, default=100)
    ap_train.add_argument("--imgsz", type=int, default=640)
    ap_train.add_argument("--batch", type=int, default=16)
    ap_train.add_argument("--device", type=str, default="0")
    ap_train.add_argument("--project", type=str, default=default_project)
    ap_train.add_argument("--name", type=str, default="y12_train")
    ap_train.add_argument("--workers", type=int, default=8)
    ap_train.add_argument(
        "--resume",
        type=str,
        default=None,
        help="Path to last.pt to resume from.",
    )
    ap_train.add_argument(
        "--close_mosaic",
        action="store_true",
        help="Close mosaic augmentation for final epochs.",
    )
    ap_train.add_argument("--seed", type=int, default=42)
    ap_train.add_argument("--patience", type=int, default=50)
    ap_train.add_argument("--optimizer", type=str, default="auto")
    ap_train.add_argument("--lr0", type=float, default=0.01)
    ap_train.add_argument("--lrf", type=float, default=0.01)
    ap_train.add_argument(
        "--degrees",
        type=float,
        default=0.0,
        help="Rotation degrees for augmentation.",
    )
    ap_train.add_argument("--hsv_h", type=float, default=0.015)
    ap_train.add_argument("--hsv_s", type=float, default=0.7)
    ap_train.add_argument("--hsv_v", type=float, default=0.4)
    ap_train.add_argument(
        "--no_mosaic", action="store_true", help="Disable mosaic augmentation."
    )
    ap_train.add_argument(
        "--cos_lr", action="store_true", help="Use cosine LR scheduler."
    )
    ap_train.add_argument(
        "--save_period",
        type=int,
        default=-1,
        help="Save checkpoint every n epochs. -1 to disable.",
    )
    ap_train.set_defaults(func=cmd_train)

    # val
    ap_val = sub.add_parser("val", help="Validate a model on a dataset.")
    ap_val.add_argument("--weights", type=str, required=True)
    ap_val.add_argument("--data", type=str, required=True)
    ap_val.add_argument("--imgsz", type=int, default=640)
    ap_val.add_argument("--batch", type=int, default=16)
    ap_val.add_argument("--device", type=str, default="0")
    ap_val.add_argument("--project", type=str, default=default_project)
    ap_val.add_argument("--name", type=str, default="y12_val")
    ap_val.add_argument("--workers", type=int, default=8)
    ap_val.add_argument("--conf", type=float, default=0.001)
    ap_val.add_argument("--iou", type=float, default=0.6)
    ap_val.set_defaults(func=cmd_val)

    # predict
    ap_pred = sub.add_parser(
        "predict", help="Run inference on images or videos."
    )
    ap_pred.add_argument("--weights", type=str, required=True)
    ap_pred.add_argument(
        "--source",
        type=str,
        required=True,
        help="Path to image/video/dir/glob.",
    )
    ap_pred.add_argument("--imgsz", type=int, default=640)
    ap_pred.add_argument("--device", type=str, default="0")
    ap_pred.add_argument("--conf", type=float, default=0.25)
    ap_pred.add_argument("--iou", type=float, default=0.45)
    ap_pred.add_argument(
        "--save", action="store_true", help="Save visualized predictions."
    )
    ap_pred.add_argument(
        "--save_txt", action="store_true", help="Save labels to txt."
    )
    ap_pred.add_argument(
        "--save_conf", action="store_true", help="Save confidences in labels."
    )
    ap_pred.add_argument("--project", type=str, default=default_project)
    ap_pred.add_argument("--name", type=str, default="y12_pred")
    ap_pred.add_argument("--vid_stride", type=int, default=1)
    ap_pred.add_argument("--max_det", type=int, default=300)
    ap_pred.set_defaults(func=cmd_predict)

    # export
    ap_exp = sub.add_parser(
        "export",
        help="Export to various formats (onnx, openvino, tflite, etc.).",
    )
    ap_exp.add_argument("--weights", type=str, required=True)
    ap_exp.add_argument(
        "--format",
        type=str,
        default="onnx",
        help="onnx, openvino, tflite, tfjs, coreml, torchscript, etc.",
    )
    ap_exp.add_argument("--imgsz", type=int, default=640)
    ap_exp.add_argument("--dynamic", action="store_true")
    ap_exp.add_argument("--simplify", action="store_true")
    ap_exp.add_argument("--half", action="store_true")
    ap_exp.add_argument("--int8", action="store_true")
    ap_exp.add_argument("--device", type=str, default="cpu")
    ap_exp.set_defaults(func=cmd_export)

    return ap


def main(argv: Optional[list[str]] = None) -> None:
    # Respect CUDA_VISIBLE_DEVICES if set; otherwise let user pass --device
    ap = build_parser()
    args = ap.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()


@dataclass
class DetectorConfig:
    """Configuration for YOLOv12 detector wrapper."""

    weights: str = "yolo12n.pt"
    device: str = "cuda"
    imgsz: int = 640
    conf: float = 0.25
    iou: float = 0.45
    max_det: int = 200
    classes: Optional[Sequence[int]] = None


class YOLO12Detector:
    """Thin wrapper around Ultralytics YOLOv12 for detector/tracker pipelines."""

    def __init__(self, config: Optional[DetectorConfig] = None) -> None:
        self.config = config or DetectorConfig()
        self.model = YOLO(self.config.weights)
        try:
            self.model.to(self.config.device)
        except Exception:
            # Older ultralytics versions move to device during predict
            pass
        self.names = getattr(self.model, "names", {})

    def detect(self, frame: np.ndarray) -> List[dict]:
        """Run detection on a single frame and return list of dicts."""
        results = self.model.predict(
            source=frame,
            imgsz=self.config.imgsz,
            conf=self.config.conf,
            iou=self.config.iou,
            device=self.config.device,
            classes=self.config.classes,
            max_det=self.config.max_det,
            verbose=False,
        )
        if not results:
            return []
        result = results[0]
        boxes = getattr(result, "boxes", None)
        if boxes is None:
            return []
        detections: List[dict] = []
        for box in boxes:
            xyxy = box.xyxy.squeeze().tolist()
            if not isinstance(xyxy, list):
                xyxy = list(xyxy)
            score = float(box.conf.squeeze().tolist())
            cls_id = int(box.cls.squeeze().tolist())
            detections.append(
                {
                    "bbox": xyxy,
                    "score": score,
                    "class_id": cls_id,
                    "label": self.names.get(cls_id, str(cls_id)),
                }
            )
        return detections
