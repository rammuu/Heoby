"""Evaluation metrics for detection, pose, and tracking."""

from __future__ import annotations

from typing import Iterable, Tuple

import numpy as np

from src.utils.structures import Detection, Track


def map_score(preds: Iterable[Detection], gts: Iterable[Detection], iou_threshold: float = 0.5) -> float:
    """Simplified mAP computation for smoke testing."""
    preds_list = list(preds)
    gts_list = list(gts)
    if not preds_list or not gts_list:
        return 0.0

    tp = 0
    matched = set()
    for pred in sorted(preds_list, key=lambda d: d.score, reverse=True):
        for idx, gt in enumerate(gts_list):
            if idx in matched:
                continue
            if _iou(pred.box, gt.box) >= iou_threshold and pred.cls == gt.cls:
                matched.add(idx)
                tp += 1
                break
    precision = tp / max(len(preds_list), 1)
    recall = tp / max(len(gts_list), 1)
    return (precision + recall) / 2.0


def hota_score(pred_tracks: Iterable[Track], gt_tracks: Iterable[Track]) -> float:
    """Toy HOTA-style metric for pipeline smoke testing."""
    pred_ids = {track.track_id for track in pred_tracks}
    gt_ids = {track.track_id for track in gt_tracks}
    if not pred_ids or not gt_ids:
        return 0.0
    intersection = len(pred_ids.intersection(gt_ids))
    union = len(pred_ids.union(gt_ids))
    return intersection / union


def _iou(box_a: np.ndarray, box_b: np.ndarray) -> float:
    x1 = max(box_a[0], box_b[0])
    y1 = max(box_a[1], box_b[1])
    x2 = min(box_a[2], box_b[2])
    y2 = min(box_a[3], box_b[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    area_a = max(0.0, box_a[2] - box_a[0]) * max(0.0, box_a[3] - box_a[1])
    area_b = max(0.0, box_b[2] - box_b[0]) * max(0.0, box_b[3] - box_b[1])
    union = area_a + area_b - inter
    return inter / union if union > 0 else 0.0
