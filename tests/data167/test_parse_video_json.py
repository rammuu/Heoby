from pathlib import Path

from src.data167.parse_video_json import (
    VideoEvent,
    load_video_metadata,
    seconds_to_frames,
    frames_to_seconds,
)


def test_load_video_metadata(tmp_path: Path) -> None:
    json_path = tmp_path / "sample.json"
    json_path.write_text(
        """
        {
          "metaData": {"fps": 30, "totalFrame": 900},
          "annotations": [
            {"action": "fall_down", "startFrame": 150, "endFrame": 200},
            {"actionName": "walk", "start": 300, "end": 360}
          ]
        }
        """,
        encoding="utf-8",
    )
    meta = load_video_metadata(json_path)
    assert meta.fps == 30
    assert meta.total_frames == 900
    assert len(meta.events) == 2
    assert isinstance(meta.events[0], VideoEvent)
    assert meta.events[0].name == "fall_down"
    assert meta.events[0].start_frame == 150


def test_frame_second_conversions() -> None:
    assert seconds_to_frames(2.0, 25.0) == 50
    assert abs(frames_to_seconds(75, 25.0) - 3.0) < 1e-6
