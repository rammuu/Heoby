"""Hysteresis-based event state machine for fall detection."""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class HysteresisConfig:
    tau: float = 0.65
    tau_low: float = 0.45
    n_consecutive: int = 6
    m_consecutive: int = 6
    cooldown_sec: float = 20.0


@dataclass
class TrackState:
    track_id: int
    active: bool = False
    consec_high: int = 0
    consec_low: int = 0
    last_event_ts: float = 0.0


class HysteresisMonitor:
    def __init__(self, config: Optional[HysteresisConfig] = None):
        self.config = config or HysteresisConfig()
        self.tracks: Dict[int, TrackState] = {}

    def update(self, track_id: int, score: float, timestamp: float) -> Optional[dict]:
        state = self.tracks.setdefault(track_id, TrackState(track_id=track_id))
        if state.active:
            if score >= self.config.tau_low:
                state.consec_low = 0
            else:
                state.consec_low += 1
                if state.consec_low >= self.config.m_consecutive:
                    state.active = False
                    state.consec_high = 0
                    state.consec_low = 0
            return None

        if timestamp - state.last_event_ts < self.config.cooldown_sec:
            return None

        if score >= self.config.tau:
            state.consec_high += 1
            if state.consec_high >= self.config.n_consecutive:
                state.active = True
                state.consec_low = 0
                state.last_event_ts = timestamp
                event = {
                    "event_id": str(uuid.uuid4()),
                    "track_id": track_id,
                    "start_ms": int(timestamp * 1000),
                    "peak_score": score,
                }
                return event
        else:
            state.consec_high = 0
        return None
