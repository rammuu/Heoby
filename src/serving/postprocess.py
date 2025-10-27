"""Post-processing rules for risk scoring and event creation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List

from src.serving.actuator import Event
from src.utils.structures import Pose, Track


@dataclass
class PostprocessConfig:
    risk_threshold: float = 0.6
    dwell_time_frames: int = 15
    classes_of_interest: List[int] = None


def evaluate_events(
    tracks: Iterable[Track],
    poses: Iterable[Pose],
    config: PostprocessConfig,
) -> List[Event]:
    """Generate events when tracks meet risk thresholds."""

    classes_of_interest = config.classes_of_interest or []
    events: List[Event] = []
    for track in tracks:
        if classes_of_interest and track.cls not in classes_of_interest:
            continue
        risk_score = min(1.0, 0.5 + 0.05 * len(track.history))
        if risk_score >= config.risk_threshold:
            events.append(
                Event(
                    track_id=track.track_id,
                    risk_score=risk_score,
                    metadata={"cls": track.cls, "history_len": len(track.history)},
                )
            )
    return events
