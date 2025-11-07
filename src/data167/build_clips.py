"""
Build positive/negative fall clips from AI Hub dataset #167.

This CLI scans video roots and their corresponding metadata to extract clip metadata
and (optionally) save clip tensors as .npy files. The script is resilient to
minor directory structure differences by attempting relative path matches.
"""

from __future__ import annotations

import argparse
import csv
import json
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional, Sequence, Tuple

import cv2
import numpy as np

from .parse_video_json import VideoEvent, load_video_metadata


@dataclass
class ClipSpec:
    clip_id: str
    label: str
    video_path: Path
    start_frame: int
    end_frame: int
    fps: float
    clip_len: int
    out_path: Optional[Path]
    metadata: dict


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build fall/non-fall clips from AI Hub dataset #167")
    parser.add_argument("--video-root", type=Path, required=True)
    parser.add_argument("--video-json-root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--clip-lens", type=int, nargs="+", default=[32, 64])
    parser.add_argument("--stride", type=int, default=16)
    parser.add_argument("--lead-sec", type=float, default=0.75, help="Pre-fall lead time in seconds")
    parser.add_argument("--min-gap", type=int, default=16, help="Minimum gap between positive windows")
    parser.add_argument("--save-npy", action="store_true", help="Decode frames and store as .npy arrays")
    parser.add_argument("--max-per-video", type=int, default=None)
    return parser.parse_args()


def find_video_json(video_path: Path, json_root: Path) -> Optional[Path]:
    """Try to locate the JSON metadata that corresponds to a video path."""
    candidates = [
        video_path.with_suffix(".json"),
        json_root / video_path.with_suffix(".json").name,
    ]
    try:
        rel = video_path.relative_to(json_root.parent)
        candidates.append(json_root / rel.with_suffix(".json"))
    except ValueError:
        pass

    for candidate in candidates:
        if candidate.exists():
            return candidate
    # Fallback: search anywhere under json_root for matching filename.
    matches = list(json_root.rglob(video_path.with_suffix(".json").name))
    if matches:
        return matches[0]
    return None


def iter_videos(video_root: Path) -> Iterable[Path]:
    return video_root.rglob("*.mp4")


def clip_windows(event: VideoEvent, fps: float, clip_len: int, lead_sec: float) -> List[Tuple[int, int]]:
    lead_frames = int(round(lead_sec * fps))
    start = max(0, event.start_frame - lead_frames)
    end = start + clip_len - 1
    return [(start, end)]


def negative_windows(total_frames: Optional[int], positives: List[Tuple[int, int]], clip_len: int, stride: int) -> List[Tuple[int, int]]:
    negatives: List[Tuple[int, int]] = []
    if total_frames is None or total_frames < clip_len:
        return negatives

    sorted_pos = sorted(positives)

    def overlaps(a_start: int, a_end: int) -> bool:
        for ps, pe in sorted_pos:
            if a_start <= pe and ps <= a_end:
                return True
        return False

    frame = 0
    while frame + clip_len <= total_frames:
        win = (frame, frame + clip_len - 1)
        if not overlaps(*win):
            negatives.append(win)
        frame += stride
    return negatives


def extract_clip(video_path: Path, start: int, end: int) -> np.ndarray:
    """Decode frames from start to end (inclusive) and return a numpy array."""
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video {video_path}")
    cap.set(cv2.CAP_PROP_POS_FRAMES, start)
    frames: List[np.ndarray] = []
    frame_idx = start
    while frame_idx <= end:
        success, frame = cap.read()
        if not success:
            break
        frames.append(frame)
        frame_idx += 1
    cap.release()
    expected = end - start + 1
    if len(frames) != expected:
        raise RuntimeError(f"Decoded {len(frames)} frames, expected {expected} from {video_path}")
    return np.stack(frames)


def build_clips_for_video(
    video_path: Path,
    json_root: Path,
    clip_lens: Sequence[int],
    lead_sec: float,
    stride: int,
    save_npy: bool,
    out_dir: Path,
    max_per_video: Optional[int],
) -> List[ClipSpec]:
    json_path = find_video_json(video_path, json_root)
    if json_path is None:
        print(f"[WARN] Video JSON not found for {video_path}")
        return []

    meta = load_video_metadata(json_path, video_path)
    specs: List[ClipSpec] = []

    for clip_len in clip_lens:
        positives = [
            window
            for event in meta.events
            if "fall" in event.name.lower()
            for window in clip_windows(event, meta.fps, clip_len, lead_sec)
        ]
        negatives = negative_windows(meta.total_frames, positives, clip_len, stride)

        for (label, windows) in (("fall", positives), ("nonfall", negatives)):
            for window in windows:
                clip_id = str(uuid.uuid4())
                clip_path = None
                if save_npy:
                    clip_array = extract_clip(video_path, window[0], window[1])
                    clip_file = out_dir / "clips" / label / f"{clip_id}.npy"
                    clip_file.parent.mkdir(parents=True, exist_ok=True)
                    np.save(clip_file, clip_array)
                    clip_path = clip_file
                specs.append(
                    ClipSpec(
                        clip_id=clip_id,
                        label=label,
                        video_path=video_path,
                        start_frame=window[0],
                        end_frame=window[1],
                        fps=meta.fps,
                        clip_len=clip_len,
                        out_path=clip_path,
                        metadata={"source": label},
                    )
                )
                if max_per_video is not None and len(specs) >= max_per_video:
                    break
            if max_per_video is not None and len(specs) >= max_per_video:
                break
        if max_per_video is not None and len(specs) >= max_per_video:
            break
    return specs


def write_index(clips: List[ClipSpec], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "index.csv"
    json_path = out_dir / "index.json"
    fields = ["clip_id", "label", "video_path", "start_frame", "end_frame", "fps", "clip_len", "clip_path"]
    with csv_path.open("w", newline="", encoding="utf-8") as f_csv:
        writer = csv.DictWriter(f_csv, fieldnames=fields)
        writer.writeheader()
        for clip in clips:
            writer.writerow(
                {
                    "clip_id": clip.clip_id,
                    "label": clip.label,
                    "video_path": str(clip.video_path),
                    "start_frame": clip.start_frame,
                    "end_frame": clip.end_frame,
                    "fps": clip.fps,
                    "clip_len": clip.clip_len,
                    "clip_path": str(clip.out_path) if clip.out_path else "",
                }
            )
    with json_path.open("w", encoding="utf-8") as f_json:
        json.dump(
            [
                {
                    "clip_id": clip.clip_id,
                    "label": clip.label,
                    "video_path": str(clip.video_path),
                    "start_frame": clip.start_frame,
                    "end_frame": clip.end_frame,
                    "fps": clip.fps,
                    "clip_len": clip.clip_len,
                    "clip_path": str(clip.out_path) if clip.out_path else None,
                    "metadata": clip.metadata,
                }
                for clip in clips
            ],
            f_json,
            ensure_ascii=False,
            indent=2,
        )
    print(f"Wrote {len(clips)} clips to {csv_path} and {json_path}")


def main() -> None:
    args = parse_args()
    all_clips: List[ClipSpec] = []
    for video_path in iter_videos(args.video_root):
        clip_specs = build_clips_for_video(
            video_path=video_path,
            json_root=args.video_json_root,
            clip_lens=args.clip_lens,
            lead_sec=args.lead_sec,
            stride=args.stride,
            save_npy=args.save_npy,
            out_dir=args.out,
            max_per_video=args.max_per_video,
        )
        all_clips.extend(clip_specs)
    write_index(all_clips, args.out)


if __name__ == "__main__":  # pragma: no cover
    main()


__all__ = [
    "ClipSpec",
    "clip_windows",
    "negative_windows",
    "build_clips_for_video",
]
