from pathlib import Path
import json

from src.training.evaluate_events import evaluate


def test_evaluate_events(tmp_path: Path):
    gt = [
        {"start_ms": 0, "end_ms": 1000},
    ]
    pred = [
        {"start_ms": 100, "end_ms": 900},
        {"start_ms": 2000, "end_ms": 3000},
    ]
    f1, mean_delay, fp_per_hour, precision = evaluate(gt, pred)
    assert f1 > 0
    assert mean_delay >= 0
