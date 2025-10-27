"""Actuator interface for triggering lights, sirens, or alerts."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Protocol


class ActuatorBackend(Protocol):
    def dispatch(self, payload: dict) -> None:
        ...


@dataclass
class Event:
    track_id: int
    risk_score: float
    metadata: dict


class NullActuator(ActuatorBackend):
    """Fallback actuator that logs events."""

    def dispatch(self, payload: dict) -> None:
        print(f"[Actuator] {payload}")


def dispatch_events(events: Iterable[Event], backend: ActuatorBackend) -> None:
    for event in events:
        backend.dispatch({"track_id": event.track_id, "risk": event.risk_score, **event.metadata})
