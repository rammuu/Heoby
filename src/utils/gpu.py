"""GPU environment helpers ensuring the project sticks to the mandated device."""

from __future__ import annotations

import os


DEFAULT_GPU_INDEX = "3"


def enforce_visible_gpu(index: str = DEFAULT_GPU_INDEX) -> None:
    """Force CUDA_VISIBLE_DEVICES to the provided index if not already set."""
    current = os.environ.get("CUDA_VISIBLE_DEVICES")
    if current is None or current != index:
        os.environ["CUDA_VISIBLE_DEVICES"] = index


def get_local_cuda_device() -> str:
    """Return the local CUDA device string after masking."""
    # After masking, frameworks see the selected GPU as cuda:0.
    return "cuda:0"
