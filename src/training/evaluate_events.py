"""Event-level evaluation for fall detection."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List, Tuple

from src.utils.mdlog import append_row


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate fall detection events JSON")
    parser.add_argument("--gt", type=Path, required=True, help="Ground-truth JSON with events")
    parser.add_argument("--pred", type=Path, required=True, help="Predicted events JSON")
    parser.add_argument("--md-log", type=Path, default=Path("reports/progress_eval.md"))
    parser.add_argument("--run-id", type=str, default="eval")
    parser.add_argument("--video", type=str, default="")
    parser.add_argument("--tracker", type=str, default="botsort")
    parser.add_argument("--reid-model", type=str, default="")
    parser.add_argument("--tau", type=float, default=0.7)
    parser.add_argument("--n", type=int, default=6)
    parser.add_argument("--notes", type=str, default="")
    return parser.parse_args()


def load_events(path: Path) -> List[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("events", [])


def time_iou(ev_a: dict, ev_b: dict) -> float:
    a_start = ev_a.get("start_ms", 0)
    a_end = ev_a.get("end_ms", a_start)
    b_start = ev_b.get("start_ms", 0)
    b_end = ev_b.get("end_ms", b_start)
    inter = max(0, min(a_end, b_end) - max(a_start, b_start))
    union = max(a_end, b_end) - min(a_start, b_start)
    return inter / union if union > 0 else 0.0


def evaluate(gt_events: List[dict], pred_events: List[dict]) -> Tuple[float, float, float, float]:
    matches = []
    used_pred = set()
    for gt in gt_events:
        best_iou = 0.0
        best_idx = None
        for idx, pred in enumerate(pred_events):
            if idx in used_pred:
                continue
            iou_val = time_iou(gt, pred)
            if iou_val > best_iou:
                best_iou = iou_val
                best_idx = idx
        if best_iou >= 0.5 and best_idx is not None:
            matches.append((gt, pred_events[best_idx]))
            used_pred.add(best_idx)

    tp = len(matches)
    fp = len(pred_events) - tp
    fn = len(gt_events) - tp
    precision = tp / (tp + fp + 1e-8)
    recall = tp / (tp + fn + 1e-8)
    f1 = 2 * precision * recall / (precision + recall + 1e-8)
    delays = [
        max(0, match[1].get("start_ms", 0) - match[0].get("start_ms", 0))
        for match in matches
    ]
    mean_delay = sum(delays) / len(delays) if delays else 0.0
    total_duration = sum(ev.get("end_ms", ev.get("start_ms", 0)) - ev.get("start_ms", 0) for ev in gt_events)
    duration_hours = max(1 / 3600, total_duration / 1000 / 3600)
    fp_per_hour = fp / duration_hours
    return f1, mean_delay, fp_per_hour, precision


def main() -> None:
    args = parse_args()
    gt_events = load_events(args.gt)
    pred_events = load_events(args.pred)
    event_f1, mean_delay, fp_per_hour, precision = evaluate(gt_events, pred_events)
    append_row(
        args.md_log,
        header=["run_id", "video", "event_f1", "mean_delay_ms", "FP_per_hour", "tracker", "reid_model", "tau", "N", "notes"],
        values=[
            args.run_id,
            args.video or Path(args.pred).stem,
            f"{event_f1:.3f}",
            f"{mean_delay:.1f}",
            f"{fp_per_hour:.3f}",
            args.tracker,
            args.reid_model,
            f"{args.tau:.2f}",
            str(args.n),
            args.notes,
        ],
    )
    print(f"Event F1={event_f1:.3f}, mean delay={mean_delay:.1f} ms, FP/h={fp_per_hour:.3f}")


if __name__ == "__main__":  # pragma: no cover
    main()
