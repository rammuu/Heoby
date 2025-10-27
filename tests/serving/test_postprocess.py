import numpy as np

from src.serving.postprocess import PostprocessConfig, evaluate_events
from src.utils.structures import Track


def test_evaluate_events_triggers_on_threshold():
    track = Track(
        track_id=1,
        box=np.array([0, 1, 2, 3], dtype=float),
        cls=0,
        confidence=0.9,
        embedding=None,
    )
    # simulate history to boost risk score
    for _ in range(20):
        track.update_history(np.array([1, 2, 3, 4], dtype=float))
    cfg = PostprocessConfig(risk_threshold=0.6, dwell_time_frames=5, classes_of_interest=[0])
    events = evaluate_events([track], [], cfg)
    assert events, "Expected event when history exceeds threshold"
