import numpy as np

from src.models.tracker_hsort import HybridSORTTracker, TrackerConfig
from src.utils.structures import Detection


def test_tracker_assigns_detections():
    tracker = HybridSORTTracker(TrackerConfig(max_age=5, min_hits=1))
    detections = [
        Detection(box=np.array([0, 0, 10, 10], dtype=float), score=0.9, cls=0),
        Detection(box=np.array([20, 20, 30, 30], dtype=float), score=0.8, cls=0),
    ]
    tracks = tracker.update(detections)
    assert len(tracks) == 2
    # Next frame slightly shifted boxes should match existing tracks
    detections_shifted = [
        Detection(box=np.array([1, 1, 11, 11], dtype=float), score=0.95, cls=0),
        Detection(box=np.array([21, 21, 31, 31], dtype=float), score=0.85, cls=0),
    ]
    tracks_updated = tracker.update(detections_shifted)
    assert {t.track_id for t in tracks_updated} == {t.track_id for t in tracks}
