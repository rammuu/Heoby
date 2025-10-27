import numpy as np

from src.utils.structures import Detection, Pose, Track


def test_detection_validates_box_shape():
    det = Detection(box=np.array([0, 1, 2, 3], dtype=np.float32), score=0.9, cls=1)
    assert det.box.tolist() == [0, 1, 2, 3]


def test_pose_validates_shape():
    keypoints = np.zeros((17, 3), dtype=np.float32)
    pose = Pose(keypoints=keypoints)
    assert pose.keypoints.shape == (17, 3)


def test_track_history_updates():
    track = Track(track_id=1, box=np.array([0, 1, 2, 3], dtype=np.float32), cls=0, confidence=0.8)
    track.update_history(np.array([1, 2, 3, 4], dtype=np.float32))
    assert len(track.history) == 1
