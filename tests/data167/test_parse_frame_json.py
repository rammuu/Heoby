from pathlib import Path

from src.data167.parse_frame_json import parse_frame_json, group_by_role


def test_parse_frame_json_normalized(tmp_path: Path) -> None:
    json_path = tmp_path / "frame__000.0s.json"
    json_path.write_text(
        """
        {
          "annotations": [
            {"class": "actor", "box": {"x": 0.1, "y": 0.2, "w": 0.3, "h": 0.4}},
            {"label": "non_actor", "bbox": {"x1": 10, "y1": 20, "x2": 110, "y2": 220}}
          ]
        }
        """,
        encoding="utf-8",
    )
    ann = parse_frame_json(json_path, image_width=640, image_height=360, fps=30.0)
    assert ann.frame_index == 0
    assert ann.timestamp_sec == 0.0
    assert len(ann.objects) == 2
    grouped = group_by_role(ann.objects)
    assert "actor" in grouped
    assert "non_actor" in grouped
    actor_bbox = grouped["actor"][0].bbox_xyxy
    # 0.1 * 640 = 64, width 0.3*640=192
    assert abs(actor_bbox[0] - 64) < 1e-6
    assert abs(actor_bbox[2] - (64 + 192)) < 1e-6
