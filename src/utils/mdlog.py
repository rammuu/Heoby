"""Utilities for appending Markdown logs (training/evaluation progress)."""

from __future__ import annotations

from pathlib import Path
from typing import Sequence


def append_row(md_path: str | Path, header: Sequence[str], values: Sequence[str]) -> None:
    md_path = Path(md_path)
    if not md_path.exists():
        header_line = "| " + " | ".join(header) + " |\n"
        separator = "| " + " | ".join("---" for _ in header) + " |\n"
        md_path.write_text(header_line + separator, encoding="utf-8")
    line = "| " + " | ".join(values) + " |\n"
    with md_path.open("a", encoding="utf-8") as fh:
        fh.write(line)


def append_training_row(
    md_path: str | Path,
    run_id: str,
    epoch: int,
    loss: float,
    val_f1: float,
    val_precision: float,
    val_recall: float,
    lr: float,
    clip_len: int,
    notes: str = "",
) -> None:
    header = [
        "run_id",
        "epoch",
        "loss",
        "val_f1",
        "val_precision",
        "val_recall",
        "lr",
        "clip_len",
        "notes",
    ]
    values = [
        run_id,
        str(epoch),
        f"{loss:.4f}",
        f"{val_f1:.4f}",
        f"{val_precision:.4f}",
        f"{val_recall:.4f}",
        f"{lr:.6f}",
        str(clip_len),
        notes or "",
    ]
    append_row(md_path, header, values)
