"""Frame preprocessing and masking helpers."""

from __future__ import annotations

from typing import Optional

import cv2
import numpy as np


def resize_frame(frame: np.ndarray, size: tuple[int, int]) -> np.ndarray:
    """Resize frame to width x height."""
    return cv2.resize(frame, size, interpolation=cv2.INTER_LINEAR)


def normalize(frame: np.ndarray) -> np.ndarray:
    """Scale frame to [0, 1] float32 range."""
    return frame.astype(np.float32) / 255.0


def apply_mask(frame: np.ndarray, mask: Optional[np.ndarray]) -> np.ndarray:
    """Apply a binary mask to a frame if provided."""
    if mask is None:
        return frame
    if mask.shape[:2] != frame.shape[:2]:
        raise ValueError("Mask and frame shapes do not align")
    return cv2.bitwise_and(frame, frame, mask=mask)
