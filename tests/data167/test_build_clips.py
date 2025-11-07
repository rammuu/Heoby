from src.data167.build_clips import clip_windows, negative_windows
from src.data167.parse_video_json import VideoEvent


def test_clip_windows_lead_time():
    event = VideoEvent(name="fall", start_frame=100, end_frame=150, attributes={})
    windows = clip_windows(event, fps=25.0, clip_len=32, lead_sec=0.5)
    assert windows[0][0] == 100 - int(round(0.5 * 25))
    assert windows[0][1] - windows[0][0] + 1 == 32


def test_negative_windows_no_overlap():
    positives = [(10, 20), (50, 60)]
    negatives = negative_windows(total_frames=100, positives=positives, clip_len=8, stride=8)
    for start, end in negatives:
        assert end - start + 1 == 8
        assert all(not (start <= pe and ps <= end) for ps, pe in positives)
