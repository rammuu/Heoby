"""Offline inference pipeline: detect -> track -> classify -> hysteresis -> events.json."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Optional

import cv2
import numpy as np
import torch

from src.common.detectors.yolo12 import DetectorConfig, YOLO12Detector
from src.common.trackers.botsort_reid import BotSortReID, BotSortConfig
from src.common.trackers.bytetrack import ByteTrack, ByteTrackConfig
from src.infer.hysteresis import HysteresisConfig, HysteresisMonitor
from src.models.tcn_fall import FallTemporalCNN


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Offline fall detection inference"
    )
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--det-weights", type=str, default="yolov12n.pt")
    parser.add_argument("--det-conf", type=float, default=0.2)
    parser.add_argument("--det-iou", type=float, default=0.45)
    parser.add_argument(
        "--det-classes",
        type=str,
        default="",
        help="Comma-separated class ids to keep (e.g., 0 for person)",
    )
    parser.add_argument("--cls-checkpoint", type=Path, required=True)
    parser.add_argument("--clip-len", type=int, default=32)
    parser.add_argument("--out", type=Path, default=Path("runs/events.json"))
    parser.add_argument(
        "--tracker", choices=["botsort", "bytetrack"], default="botsort"
    )
    parser.add_argument("--device", type=str, default="cuda")
    parser.add_argument("--tau", type=float, default=0.65)
    parser.add_argument("--tau-low", type=float, default=0.45)
    parser.add_argument("--n-consec", type=int, default=6)
    parser.add_argument("--m-consec", type=int, default=6)
    parser.add_argument("--cooldown", type=float, default=20.0)
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Print per-frame detection/track counts and scores",
    )
    return parser.parse_args()


def crop_patch(
    frame: np.ndarray, bbox: List[float], size: int = 128
) -> np.ndarray:
    h, w = frame.shape[:2]
    x1, y1, x2, y2 = map(int, bbox)
    x1 = max(0, x1)
    y1 = max(0, y1)
    x2 = min(w, x2)
    y2 = min(h, y2)
    crop = frame[y1:y2, x1:x2]
    if crop.size == 0:
        return np.zeros((size, size, 3), dtype=np.uint8)
    return cv2.resize(crop, (size, size))


def main() -> None:
    args = parse_args()
    device = torch.device(args.device if torch.cuda.is_available() else "cpu")

    classes = (
        [int(x) for x in args.det_classes.split(",") if x.strip()]
        if args.det_classes
        else None
    )
    detector = YOLO12Detector(
        DetectorConfig(
            weights=args.det_weights,
            device=str(device),
            conf=args.det_conf,
            iou=args.det_iou,
            classes=classes,
        )
    )
    if args.tracker == "botsort":
        tracker = BotSortReID(BotSortConfig())
    else:
        tracker = ByteTrack(ByteTrackConfig())

    monitor = HysteresisMonitor(
        HysteresisConfig(
            tau=args.tau,
            tau_low=args.tau_low,
            n_consecutive=args.n_consec,
            m_consecutive=args.m_consec,
            cooldown_sec=args.cooldown,
        )
    )
    classifier = FallTemporalCNN().to(device)
    checkpoint = torch.load(
        args.cls_checkpoint, map_location=device, weights_only=True
    )
    classifier.load_state_dict(checkpoint["model"])
    classifier.eval()

    cap = cv2.VideoCapture(str(args.video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    track_buffers: Dict[int, List[np.ndarray]] = {}
    events: List[dict] = []
    frame_idx = 0
    while True:
        success, frame = cap.read()
        if not success:
            break
        detections = detector.detect(frame)
        for det in detections:
            det["crop"] = crop_patch(frame, det["bbox"])
        track_objects = tracker.update(detections)
        if args.debug:
            print(
                f"[frame {frame_idx:05d}] dets={len(detections)} tracks={len(track_objects)}"
            )
        timestamp = frame_idx / fps

        for track in track_objects:
            buffer = track_buffers.setdefault(track.track_id, [])
            crop = crop_patch(frame, track.bbox)
            buffer.append(crop)
            if len(buffer) > args.clip_len:
                buffer.pop(0)
            if len(buffer) == args.clip_len:
                clip_tensor = (
                    torch.from_numpy(np.stack(buffer))
                    .permute(3, 0, 1, 2)
                    .unsqueeze(0)
                    .to(device)
                    .float()
                    / 255.0
                )
                with torch.no_grad():
                    score = torch.sigmoid(classifier(clip_tensor)).item()
                if args.debug:
                    print(
                        f"    track={track.track_id:03d} score={score:.3f} bbox={track.bbox}"
                    )
                event = monitor.update(track.track_id, score, timestamp)
                if event:
                    event["end_ms"] = event["start_ms"] + int(
                        args.clip_len / fps * 1000
                    )
                    event["boxes"] = [
                        {
                            "ts_ms": event["start_ms"],
                            "bbox": track.bbox,
                            "score": score,
                        }
                    ]
                    event["type"] = "fall"
                    events.append(event)
        frame_idx += 1

    cap.release()
    output = {
        "video": str(args.video),
        "events": events,
        "metrics": {"processed_frames": frame_idx},
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Wrote events to {args.out}")


if __name__ == "__main__":  # pragma: no cover
    main()
