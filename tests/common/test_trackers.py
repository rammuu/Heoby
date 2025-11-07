import numpy as np

from src.common.trackers.botsort_reid import BotSortReID, BotSortConfig
from src.common.trackers.bytetrack import ByteTrack, ByteTrackConfig


def test_botsort_association():
    tracker = BotSortReID(BotSortConfig(reid_weights=None))
    detections = [{"bbox": [0, 0, 100, 100], "score": 0.9}]
    tracks = tracker.update(detections)
    assert len(tracks) == 1
    track_id = tracks[0].track_id
    detections = [{"bbox": [5, 5, 105, 105], "score": 0.8}]
    tracks = tracker.update(detections)
    assert tracks[0].track_id == track_id


def test_bytetrack_basic():
    tracker = ByteTrack(ByteTrackConfig(iou_thresh=0.1))
    dets = [{"bbox": [0, 0, 10, 10], "score": 0.9}, {"bbox": [50, 50, 60, 60], "score": 0.8}]
    tracks = tracker.update(dets)
    assert len(tracks) == 2
