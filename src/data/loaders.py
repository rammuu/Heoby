"""Video and annotation loading utilities."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Iterator, Tuple

import cv2
import numpy as np


def iter_video_frames(path: str | Path) -> Iterator[np.ndarray]:
    """Yield frames from a video file using OpenCV."""
    capture = cv2.VideoCapture(str(path))
    if not capture.isOpened():
        raise FileNotFoundError(f"Unable to open video: {path}")
    try:
        while True:
            success, frame = capture.read()
            if not success:
                break
            yield frame
    finally:
        capture.release()


def chunked(iterable: Iterable[np.ndarray], size: int) -> Iterator[Tuple[np.ndarray, ...]]:
    """Group iterable into fixed-sized tuples."""
    chunk: list[np.ndarray] = []
    for frame in iterable:
        chunk.append(frame)
        if len(chunk) == size:
            yield tuple(chunk)
            chunk.clear()
    if chunk:
        yield tuple(chunk)
