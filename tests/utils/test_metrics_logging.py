from datetime import datetime
from pathlib import Path

import pytest

from src.utils.metrics_logging import (
    append_detection_metrics,
    append_detection_metrics_from_dict,
    append_pose_metrics,
    append_pose_metrics_from_dict,
)


def test_append_detection_metrics_from_csv(tmp_path: Path) -> None:
    csv_path = tmp_path / "results.csv"
    csv_path.write_text(
        "epoch,metrics/mAP50(B),metrics/mAP50-95(B),metrics/precision(B),metrics/recall(B)\n"
        "49,0.65,0.44,0.78,0.71\n",
        encoding="utf-8",
    )
    metrics_path = tmp_path / "metrics.md"
    append_detection_metrics(
        results_csv=csv_path,
        metrics_path=metrics_path,
        checkpoint="weights/best.pt",
        timestamp=datetime(2025, 1, 1, 12, 0, 0),
    )
    content = metrics_path.read_text(encoding="utf-8").strip().splitlines()
    assert content[0].startswith("DateTime |")
    assert "weights/best.pt" in content[-1]
    assert "0.6500" in content[-1]


def test_append_detection_metrics_from_dict(tmp_path: Path) -> None:
    metrics_path = tmp_path / "metrics.md"
    append_detection_metrics_from_dict(
        metrics_dict={
            "metrics/mAP50": 0.5,
            "metrics/mAP50-95": 0.35,
            "metrics/precision": 0.8,
            "metrics/recall": 0.6,
        },
        metrics_path=metrics_path,
        checkpoint="weights/last.pt",
        timestamp=datetime(2025, 1, 1, 13, 0, 0),
    )
    content = metrics_path.read_text(encoding="utf-8")
    assert "weights/last.pt" in content
    assert "0.8000" in content


def test_append_pose_metrics(tmp_path: Path) -> None:
    metrics_json = tmp_path / "pose.json"
    metrics_json.write_text('{"AP": 0.66, "AP50": 0.85, "AP75": 0.72}', encoding="utf-8")
    metrics_path = tmp_path / "pose_metrics.md"
    append_pose_metrics(
        metrics_json=metrics_json,
        metrics_path=metrics_path,
        checkpoint="best.pth",
        timestamp=datetime(2025, 1, 1, 14, 0, 0),
    )
    content = metrics_path.read_text(encoding="utf-8")
    assert "best.pth" in content
    assert "0.6600" in content


def test_append_pose_metrics_from_dict_missing_key(tmp_path: Path) -> None:
    metrics_path = tmp_path / "pose_metrics.md"
    append_pose_metrics_from_dict(
        metrics_dict={"oks_ap": 0.5, "oks_ap50": 0.7, "oks_ap75": 0.6},
        metrics_path=metrics_path,
        checkpoint="custom.pth",
        timestamp=datetime(2025, 1, 1, 15, 0, 0),
    )
    content = metrics_path.read_text(encoding="utf-8")
    assert "custom.pth" in content
    assert "0.5000" in content
