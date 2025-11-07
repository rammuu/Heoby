"""
Frame-level JSON parser for AI-Hub falldown dataset (#167).

Each frame JSON typically stores normalized bounding boxes (0-1) for actors and
non-actors. This module converts them into pixel coordinates and groups results
per timestamp.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple


@dataclass
class FrameObject:
    """Single bounding box annotation."""

    label: str
    bbox_xyxy: Tuple[float, float, float, float]
    score: Optional[float] = None
    attributes: Optional[dict] = None


@dataclass
class FrameAnnotation:
    """Annotations for a single frame."""

    frame_index: int
    timestamp_sec: Optional[float]
    objects: List[FrameObject]


def _to_xyxy(bbox: dict, width: int, height: int) -> Tuple[float, float, float, float]:
    """Convert a bbox dict to absolute pixel xyxy coordinates."""
    if {"x1", "y1", "x2", "y2"} <= bbox.keys():
        x1 = float(bbox["x1"]) * width if bbox["x1"] <= 1 else float(bbox["x1"])
        y1 = float(bbox["y1"]) * height if bbox["y1"] <= 1 else float(bbox["y1"])
        x2 = float(bbox["x2"]) * width if bbox["x2"] <= 1 else float(bbox["x2"])
        y2 = float(bbox["y2"]) * height if bbox["y2"] <= 1 else float(bbox["y2"])
        return x1, y1, x2, y2

    if {"x", "y", "w", "h"} <= bbox.keys():
        x = float(bbox["x"])
        y = float(bbox["y"])
        w = float(bbox["w"])
        h = float(bbox["h"])
        if x <= 1 and y <= 1 and w <= 1 and h <= 1:
            x *= width
            y *= height
            w *= width
            h *= height
        return x, y, x + w, y + h

    if {"width", "height"} <= bbox.keys() and {"centerX", "centerY"} <= bbox.keys():
        w = float(bbox["width"])
        h = float(bbox["height"])
        cx = float(bbox["centerX"])
        cy = float(bbox["centerY"])
        if cx <= 1 and cy <= 1 and w <= 1 and h <= 1:
            cx *= width
            cy *= height
            w *= width
            h *= height
        return cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2

    raise ValueError(f"Unsupported bbox schema: {bbox}")


def _objects_from_entry(entry: dict, width: int, height: int) -> List[FrameObject]:
    objects: List[FrameObject] = []
    annotations = entry.get("annotations") or entry.get("objects") or entry.get("labels")
    if not isinstance(annotations, list):
        return objects

    for obj in annotations:
        if not isinstance(obj, dict):
            continue
        bbox = obj.get("box") or obj.get("bbox") or obj.get("shape") or obj
        try:
            xyxy = _to_xyxy(bbox, width, height)
        except (ValueError, KeyError, TypeError):
            continue

        label = (
            obj.get("class")
            or obj.get("label")
            or obj.get("role")
            or obj.get("object")
            or "unknown"
        )
        score = obj.get("score") or obj.get("confidence")
        objects.append(
            FrameObject(
                label=str(label),
                bbox_xyxy=xyxy,
                score=float(score) if isinstance(score, (int, float)) else None,
                attributes=obj,
            )
        )
    return objects


def parse_frame_json(
    json_path: str | Path,
    image_width: int,
    image_height: int,
    fps: Optional[float] = None,
) -> FrameAnnotation:
    """Parse a single frame JSON file."""
    json_path = Path(json_path)
    data = json.loads(json_path.read_text(encoding="utf-8"))
    # frame index may be encoded in file name ( ... __000.0s.json )
    frame_index = _infer_frame_index(json_path)
    timestamp = None
    if fps is not None and frame_index is not None:
        timestamp = frame_index / fps

    objects = _objects_from_entry(data, image_width, image_height)

    return FrameAnnotation(
        frame_index=frame_index if frame_index is not None else -1,
        timestamp_sec=timestamp,
        objects=objects,
    )


def _infer_frame_index(path: Path) -> Optional[int]:
    # filenames often end with "__000.0s.json"
    stem = path.stem
    if "__" in stem:
        suffix = stem.split("__")[-1]
        if suffix.endswith("s"):
            suffix = suffix[:-1]
        suffix = suffix.replace(".", "")
        if suffix.isdigit():
            return int(suffix)
    return None


def group_by_role(objects: Sequence[FrameObject]) -> Dict[str, List[FrameObject]]:
    grouped: Dict[str, List[FrameObject]] = {}
    for obj in objects:
        key = obj.label.lower()
        grouped.setdefault(key, []).append(obj)
    return grouped


__all__ = [
    "FrameObject",
    "FrameAnnotation",
    "parse_frame_json",
    "group_by_role",
]
