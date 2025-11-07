"""Dataset utilities for falldown clip classification."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

import cv2
import numpy as np
import torch
from torch.utils.data import Dataset


@dataclass
class ClipRecord:
    clip_id: str
    label: int
    clip_path: Optional[Path]
    video_path: Path
    start_frame: int
    end_frame: int
    fps: float
    clip_len: int


def load_index(index_csv: str | Path) -> List[ClipRecord]:
    records: List[ClipRecord] = []
    with open(index_csv, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            label = 1 if row.get("label", "").lower() == "fall" else 0
            clip_path = Path(row["clip_path"]) if row.get("clip_path") else None
            video_path = Path(row["video_path"])
            records.append(
                ClipRecord(
                    clip_id=row["clip_id"],
                    label=label,
                    clip_path=clip_path if clip_path and clip_path.exists() else None,
                    video_path=video_path,
                    start_frame=int(row["start_frame"]),
                    end_frame=int(row["end_frame"]),
                    fps=float(row["fps"]),
                    clip_len=int(row["clip_len"]),
                )
            )
    return records


class ClipDataset(Dataset):
    """PyTorch dataset that loads clips from .npy files or decodes from video on the fly."""

    def __init__(
        self,
        records: Sequence[ClipRecord],
        resize_hw: Tuple[int, int] = (112, 112),
        transform=None,
    ) -> None:
        self.records = list(records)
        self.resize_hw = resize_hw
        self.transform = transform

    def __len__(self) -> int:
        return len(self.records)

    def _decode_video(self, record: ClipRecord) -> np.ndarray:
        cap = cv2.VideoCapture(str(record.video_path))
        if not cap.isOpened():
            raise RuntimeError(f"Cannot open video {record.video_path}")
        cap.set(cv2.CAP_PROP_POS_FRAMES, record.start_frame)
        frames: List[np.ndarray] = []
        frame = record.start_frame
        while frame <= record.end_frame:
            ok, img = cap.read()
            if not ok:
                break
            frames.append(img)
            frame += 1
        cap.release()
        expected = record.end_frame - record.start_frame + 1
        if len(frames) != expected:
            raise RuntimeError(f"Decoded {len(frames)} frames, expected {expected}")
        return np.stack(frames, axis=0)

    def _load_clip(self, record: ClipRecord) -> np.ndarray:
        if record.clip_path and record.clip_path.exists():
            data = np.load(record.clip_path)
            if data.shape[0] != record.clip_len:
                raise ValueError(f"Clip length mismatch for {record.clip_path}")
            return data
        return self._decode_video(record)

    def __getitem__(self, idx: int):
        record = self.records[idx]
        frames = self._load_clip(record)
        frames = frames.astype(np.float32) / 255.0
        resized = np.stack(
            [
                cv2.resize(frame, self.resize_hw[::-1], interpolation=cv2.INTER_LINEAR)
                for frame in frames
            ],
            axis=0,
        )
        tensor = torch.from_numpy(resized).permute(0, 3, 1, 2)  # T, C, H, W
        tensor = tensor.permute(1, 0, 2, 3)  # C, T, H, W
        if self.transform is not None:
            tensor = self.transform(tensor)
        label = torch.tensor(float(record.label), dtype=torch.float32)
        return tensor, label
