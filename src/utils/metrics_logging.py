"""Helpers for appending training metrics to markdown logs."""

from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, Mapping, Sequence


DETECTION_HEADERS = [
    "DateTime",
    "Checkpoint",
    "mAP@50",
    "mAP@50-95",
    "Precision",
    "Recall",
]

POSE_HEADERS = [
    "DateTime",
    "Checkpoint",
    "AP(OKS)",
    "AP50",
    "AP75",
]


def append_detection_metrics(
    *,
    results_csv: Path,
    metrics_path: Path,
    checkpoint: str,
    timestamp: datetime | None = None,
) -> None:
    """Append the final row of a YOLO results.csv to metrics.md."""
    if not results_csv.exists():
        raise FileNotFoundError(f"results.csv not found at {results_csv}")

    with results_csv.open("r", newline="") as handle:
        reader = list(csv.DictReader(handle))
    if not reader:
        raise ValueError(f"No rows found in {results_csv}")

    final_row = reader[-1]
    metrics = {
        "DateTime": _format_timestamp(timestamp),
        "Checkpoint": checkpoint,
        "mAP@50": _find_value(
            final_row,
            ["metrics/mAP50(B)", "metrics/mAP50"], default="N/A"
        ),
        "mAP@50-95": _find_value(
            final_row,
            ["metrics/mAP50-95(B)", "metrics/mAP50-95"], default="N/A"
        ),
        "Precision": _find_value(
            final_row,
            ["metrics/precision(B)", "metrics/precision"], default="N/A"
        ),
        "Recall": _find_value(
            final_row,
            ["metrics/recall(B)", "metrics/recall"], default="N/A"
        ),
    }
    _append_markdown(metrics_path, DETECTION_HEADERS, metrics.values())


def append_detection_metrics_from_dict(
    *,
    metrics_dict: Mapping[str, float],
    metrics_path: Path,
    checkpoint: str,
    timestamp: datetime | None = None,
) -> None:
    """Append detection metrics using a metrics dictionary."""
    metrics = {
        "DateTime": _format_timestamp(timestamp),
        "Checkpoint": checkpoint,
        "mAP@50": _safe_lookup(metrics_dict, ["metrics/mAP50", "map50"]),
        "mAP@50-95": _safe_lookup(metrics_dict, ["metrics/mAP50-95", "map"]),
        "Precision": _safe_lookup(metrics_dict, ["metrics/precision", "precision"]),
        "Recall": _safe_lookup(metrics_dict, ["metrics/recall", "recall"]),
    }
    _append_markdown(metrics_path, DETECTION_HEADERS, metrics.values())


def append_pose_metrics(
    *,
    metrics_json: Path,
    metrics_path: Path,
    checkpoint: str,
    timestamp: datetime | None = None,
) -> None:
    """Append pose metrics from a JSON results file emitted by MMPose."""
    if not metrics_json.exists():
        raise FileNotFoundError(f"Pose metrics JSON not found at {metrics_json}")
    metrics_dict = json.loads(metrics_json.read_text())
    append_pose_metrics_from_dict(
        metrics_dict=metrics_dict,
        metrics_path=metrics_path,
        checkpoint=checkpoint,
        timestamp=timestamp,
    )


def append_pose_metrics_from_dict(
    *,
    metrics_dict: Mapping[str, float],
    metrics_path: Path,
    checkpoint: str,
    timestamp: datetime | None = None,
) -> None:
    """Append pose metrics supplied as a dictionary."""
    metrics = {
        "DateTime": _format_timestamp(timestamp),
        "Checkpoint": checkpoint,
        "AP(OKS)": _safe_lookup(metrics_dict, ["AP", "AP(OKS)", "oks_ap"]),
        "AP50": _safe_lookup(metrics_dict, ["AP50", "AP@0.5", "oks_ap50"]),
        "AP75": _safe_lookup(metrics_dict, ["AP75", "AP@0.75", "oks_ap75"]),
    }
    _append_markdown(metrics_path, POSE_HEADERS, metrics.values())


def _format_timestamp(timestamp: datetime | None) -> str:
    ts = timestamp or datetime.now()
    return ts.strftime("%Y-%m-%d %H:%M:%S")


def _append_markdown(path: Path, headers: Sequence[str], row: Iterable) -> None:
    """Append a row to a pipe-separated markdown table."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        header_line = " | ".join(headers)
        separator = " | ".join("---" for _ in headers)
        path.write_text(f"{header_line}\n{separator}\n")
    with path.open("a", encoding="utf-8") as handle:
        handle.write(" | ".join(map(_stringify, row)) + "\n")


def _stringify(value: object) -> str:
    if value is None:
        return "N/A"
    if isinstance(value, float):
        return f"{value:.4f}"
    return str(value)


def _find_value(row: Mapping[str, str], keys: Sequence[str], default: str) -> str:
    for key in keys:
        if key in row and row[key] != "":
            return row[key]
    return default


def _safe_lookup(metrics: Mapping[str, float], keys: Sequence[str]) -> float | str:
    for key in keys:
        if key in metrics:
            return metrics[key]
    return "N/A"
