"""Lightweight context manager wrapping torch.profiler or cProfile."""

from __future__ import annotations

import contextlib
from typing import Iterator, Optional

try:
    import torch.profiler as torch_profiler
except ModuleNotFoundError:  # pragma: no cover - torch optional for tests
    torch_profiler = None


@contextlib.contextmanager
def inference_profiler(
    enabled: bool = False,
    activities: Optional[list[str]] = None,
    schedule: Optional[dict] = None,
    on_trace_ready=None,
) -> Iterator[Optional[object]]:
    """Context manager that yields a torch profiler if torch is installed and profiling enabled."""

    if not enabled or torch_profiler is None:
        yield None
        return

    activities = activities or ["CPU"]
    schedule = schedule or {"wait": 1, "warmup": 1, "active": 3, "repeat": 1}

    with torch_profiler.profile(
        activities=[getattr(torch_profiler.ProfilerActivity, act) for act in activities],
        schedule=torch_profiler.schedule(**schedule),
        on_trace_ready=on_trace_ready,
        record_shapes=True,
        with_stack=True,
    ) as profiler:
        yield profiler
