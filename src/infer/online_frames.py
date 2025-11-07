"""Online inference loop for RTSP streams."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import cv2
import numpy as np
import torch

from src.common.detectors.yolo12 import DetectorConfig, YOLO12Detector
from src.common.trackers.botsort_reid import BotSortReID, BotSortConfig
from src.infer.hysteresis import HysteresisMonitor, HysteresisConfig
from src.models.tcn_fall import FallTemporalCNN
from .offline_video import crop_patch


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Online fall detection (RTSP)")
    parser.add_argument("--rtsp", type=str, required=True)
    parser.add_argument("--det-weights", type=str, default="yolov12n.pt")
    parser.add_argument("--cls-checkpoint", type=Path, required=True)
    parser.add_argument("--clip-len", type=int, default=32)
    parser.add_argument("--out", type=Path, default=Path("runs/events_online.json"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    detector = YOLO12Detector(DetectorConfig(weights=args.det_weights, device=str(device)))
    tracker = BotSortReID(BotSortConfig())
    monitor = HysteresisMonitor(HysteresisConfig())
    classifier = FallTemporalCNN().to(device)
    checkpoint = torch.load(args.cls_checkpoint, map_location=device)
    classifier.load_state_dict(checkpoint["model"])
    classifier.eval()

    cap = cv2.VideoCapture(args.rtsp)
    if not cap.isOpened():
        raise RuntimeError(f"Unable to open RTSP stream {args.rtsp}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    track_buffers = {}
    events = []

    frame_idx = 0
    start_time = time.time()
    while True:
        success, frame = cap.read()
        if not success:
            break
        detections = detector.detect(frame)
        for det in detections:
            det["crop"] = crop_patch(frame, det["bbox"])
        tracks = tracker.update(detections)
        timestamp = frame_idx / fps
        for track in tracks:
            buffer = track_buffers.setdefault(track.track_id, [])
            buffer.append(crop_patch(frame, track.bbox))
            if len(buffer) > args.clip_len:
                buffer.pop(0)
            if len(buffer) == args.clip_len:
                clip_tensor = torch.from_numpy(np.stack(buffer)).permute(3, 0, 1, 2).unsqueeze(0).float().to(device) / 255.0
                with torch.no_grad():
                    score = torch.sigmoid(classifier(clip_tensor)).item()
                event = monitor.update(track.track_id, score, timestamp)
                if event:
                    event["type"] = "fall"
                    event["boxes"] = [{"ts_ms": event["start_ms"], "bbox": track.bbox, "score": score}]
                    events.append(event)
        frame_idx += 1

    cap.release()
    duration = time.time() - start_time
    output = {"stream_id": args.rtsp, "events": events, "metrics": {"processed_frames": frame_idx, "duration_sec": duration}}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Events saved to {args.out}")


if __name__ == "__main__":  # pragma: no cover
    main()
