"""
Utilities for parsing AI-Hub abnormal-behavior (falldown) video-level JSON files.

Each video JSON typically contains metadata such as fps, totalFrame, and a list of
events describing action names and frame intervals. The schema varies slightly
between releases, so this module attempts to be resilient to naming differences.

Example JSON fragment (fields may vary):
{
  "metaData": {
      "fps": 29.97,
      "totalFrame": 1234
  },
  "annotations": [
      {
          "action": "fall_down",
          "startFrame": 540,
          "endFrame": 610
      }
  ]
}
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional

try:
    import cv2
except ModuleNotFoundError:  # pragma: no cover
    cv2 = None

@dataclass
class VideoEvent:
    """Represents a labeled action segment inside a video."""

    name: str
    start_frame: int
    end_frame: int
    attributes: dict

    def duration_frames(self) -> int:
        return max(0, self.end_frame - self.start_frame + 1)


@dataclass
class VideoMetadata:
    """Metadata for a single video clip."""

    video_path: Path
    json_path: Path
    fps: float
    total_frames: Optional[int]
    events: List[VideoEvent]


def _extract_number(blob: dict, keys: Iterable[str], default: Optional[float] = None) -> Optional[float]:
    for key in keys:
        if key in blob and isinstance(blob[key], (int, float)):
            return float(blob[key])
    return default


def _find_events(data: dict) -> List[dict]:
    """Return candidate event dictionaries regardless of nesting."""
    candidates: List[dict] = []
    for key in ("annotations", "actions", "events"):
        items = data.get(key)
        if isinstance(items, list):
            candidates.extend([item for item in items if isinstance(item, dict)])
    # some JSON uses {"metaData": {"event": [...]}}
    meta = data.get("metaData") or data.get("metadata")
    if isinstance(meta, dict):
        for key in ("annotations", "actions", "events"):
            items = meta.get(key)
            if isinstance(items, list):
                candidates.extend([item for item in items if isinstance(item, dict)])
    return candidates


def _event_name(item: dict) -> str:
    for key in ("action", "actionName", "event", "label", "name"):
        value = item.get(key)
        if isinstance(value, str):
            return value
    return "unknown"


def _frame_value(item: dict, *keys: str, fallback: Optional[float] = None) -> Optional[float]:
    for key in keys:
        value = item.get(key)
        if isinstance(value, (int, float)):
            return float(value)
    return fallback


def frames_to_seconds(frame: float, fps: float) -> float:
    """Convert frame index to seconds."""
    if fps <= 0:
        raise ValueError("FPS must be positive")
    return frame / fps


def seconds_to_frames(seconds: float, fps: float) -> int:
    """Convert seconds to nearest frame index."""
    if fps <= 0:
        raise ValueError("FPS must be positive")
    return int(round(seconds * fps))


def _probe_video_props(video_path: Path) -> tuple[Optional[float], Optional[int]]:
    if cv2 is None or not video_path.exists():
        return None, None
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        return None, None
    fps = cap.get(cv2.CAP_PROP_FPS) or None
    frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT) or None
    cap.release()
    return (float(fps) if fps and fps > 0 else None, int(frame_count) if frame_count and frame_count > 0 else None)


def load_video_metadata(json_path: str | Path, video_path: Optional[str | Path] = None) -> VideoMetadata:
    """Parse a video-level JSON file and return metadata."""
    json_path = Path(json_path)
    if video_path is None:
        # default: replace extension with .mp4 or remove suffix
        candidate = json_path.with_suffix(".mp4")
        video_path = candidate if candidate.exists() else json_path
    video_path = Path(video_path)

    data = json.loads(json_path.read_text(encoding="utf-8"))

    meta_section = data.get("metaData") or data.get("metadata") or data
    fps = _extract_number(meta_section, ("fps", "FPS", "frameRate", "frame_rate"), default=None)
    total_frames = _extract_number(meta_section, ("totalFrame", "totalFrames", "numFrames"), default=None)
    if fps is None or total_frames is None:
        probed_fps, probed_frames = _probe_video_props(video_path)
        if fps is None:
            fps = probed_fps
        if total_frames is None:
            total_frames = probed_frames
    if fps is None:
        raise ValueError(f"FPS not found in {json_path} and could not be inferred from {video_path}")
    total_frames_int = int(total_frames) if total_frames is not None else None

    events: List[VideoEvent] = []
    for item in _find_events(data):
        start = _frame_value(item, "startFrame", "start_frame", "start", fallback=None)
        end = _frame_value(item, "endFrame", "end_frame", "end", fallback=None)
        if start is None or end is None:
            continue
        event = VideoEvent(
            name=_event_name(item),
            start_frame=int(round(start)),
            end_frame=int(round(end)),
            attributes=item,
        )
        events.append(event)

    return VideoMetadata(
        video_path=video_path,
        json_path=json_path,
        fps=float(fps),
        total_frames=total_frames_int,
        events=sorted(events, key=lambda e: e.start_frame),
    )


__all__ = [
    "VideoMetadata",
    "VideoEvent",
    "load_video_metadata",
    "frames_to_seconds",
    "seconds_to_frames",
]
