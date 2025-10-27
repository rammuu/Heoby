import numpy as np

from src.serving.engine import PipelineEngine, PipelineState
from src.utils.structures import Detection, Pose, Track


class DummyDetector:
    def detect(self, frame):
        box = np.array([0, 0, frame.shape[1] - 1, frame.shape[0] - 1], dtype=float)
        return type("Result", (), {"detections": [Detection(box=box, score=0.9, cls=0)]})()


class DummyPose:
    def infer(self, frame, detections):
        keypoints = np.zeros((17, 3), dtype=float)
        return [Pose(keypoints=keypoints, detection_id=0) for _ in detections]


class DummyTracker:
    def __init__(self):
        self._id = 1

    def update(self, detections, poses=None, embeddings=None):
        tracks = []
        for det in detections:
            tracks.append(
                Track(
                    track_id=self._id,
                    box=det.box,
                    cls=det.cls,
                    confidence=det.score,
                    embedding=None,
                )
            )
            self._id += 1
        return tracks


def test_pipeline_engine_yields_states():
    frame = np.zeros((4, 4, 3), dtype=np.uint8)
    engine = PipelineEngine(
        detector=DummyDetector(),
        tracker=DummyTracker(),
        pose_estimator=DummyPose(),
    )

    # monkeypatch iter_video_frames to use numpy file
    import src.data.loaders as loaders

    original_iter = loaders.iter_video_frames

    def fake_iter(path):
        yield frame

    loaders.iter_video_frames = fake_iter  # type: ignore[assignment]

    try:
        states = list(engine.run_on_video("dummy.mp4"))
    finally:
        loaders.iter_video_frames = original_iter  # type: ignore[assignment]

    assert states
    first_state = states[0]
    assert isinstance(first_state, PipelineState)
    assert len(first_state.detections) == 1
    assert len(first_state.poses) == 1
    assert len(first_state.tracks) == 1
