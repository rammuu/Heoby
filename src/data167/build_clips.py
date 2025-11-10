"""
Build positive/negative fall clips from AI Hub dataset #167.

Key design:
- Default: index-only (no .npy) → tiny storage footprint
- Resume-safe: skip rows that already exist in index; skip existing .npy
- Stream/append CSV + JSONL (no large in-memory JSON)
- Atomic writes for arrays (.tmp → os.replace)
- Disk guard: stop early if filesystem usage exceeds threshold
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional, Sequence, Tuple, Set

import cv2
import numpy as np
import shutil  # disk_usage

from .parse_video_json import VideoEvent, load_video_metadata


# ----------------------------- Data types


@dataclass
class ClipSpec:
    clip_id: str
    label: str  # "fall" | "nonfall"
    video_path: Path
    start_frame: int
    end_frame: int
    fps: float
    clip_len: int
    out_path: Optional[Path]
    metadata: dict


# ----------------------------- CLI


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Build fall/non-fall clip index from AI Hub dataset #167 (space-safe, resumable)."
    )
    p.add_argument("--video-root", type=Path, required=True)
    p.add_argument("--video-json-root", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)

    p.add_argument("--clip-lens", type=int, nargs="+", default=[32, 64])
    p.add_argument("--stride", type=int, default=16)
    p.add_argument(
        "--lead-sec", type=float, default=0.75, help="Pre-fall lead time (sec)"
    )
    p.add_argument(
        "--min-gap",
        type=int,
        default=16,
        help="(reserved) min gap between positives",
    )
    p.add_argument("--max-per-video", type=int, default=None)

    # Space-safe defaults: index-only (write CSV/JSONL), don't save arrays unless requested
    p.add_argument(
        "--save-index",
        action="store_true",
        default=True,
        help="Write/append index.csv and index.jsonl (default: on)",
    )
    p.add_argument(
        "--save-npy",
        action="store_true",
        help="Decode frames and store as .npy arrays (off by default)",
    )  # store_true → default False. :contentReference[oaicite:3]{index=3}
    p.add_argument(
        "--resume",
        action="store_true",
        help="Skip clips already present in index and existing files",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Enumerate clips but do not write anything",
    )

    # Negatives control
    p.add_argument(
        "--neg-pos-ratio",
        type=float,
        default=1.0,
        help="Max negatives per positive window (default: 1.0)",
    )

    # Safety: abort if disk is (almost) full
    p.add_argument(
        "--disk-guard-pct",
        type=float,
        default=95.0,
        help="Abort if disk usage exceeds this percent (default: 95)",
    )

    return p.parse_args()


# ----------------------------- Helpers


def disk_over_limit(path: Path, guard_pct: float) -> bool:
    """Return True if used% of the filesystem that backs 'path' exceeds guard_pct."""
    total, used, _free = shutil.disk_usage(
        path
    )  # stdlib API for mount stats. :contentReference[oaicite:4]{index=4}
    used_pct = (used / total * 100.0) if total else 100.0
    return used_pct >= guard_pct


def atomic_save_npy(array: np.ndarray, out_file: Path) -> None:
    """
    Save to adjacent temp file, then atomically replace the target (same FS).
    os.replace() atomically overwrites on POSIX & Windows when on same filesystem. :contentReference[oaicite:5]{index=5}
    """
    out_file.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_file.with_suffix(out_file.suffix + ".tmp")
    np.save(tmp, array)
    os.replace(tmp, out_file)


def load_resume_keys(csv_path: Path) -> Set[Tuple[str, int, int, int, str]]:
    """
    Read existing index.csv and return a set of keys to support --resume.
    Key: (video_path, start_frame, end_frame, clip_len, label)
    """
    keys: Set[Tuple[str, int, int, int, str]] = set()
    if not csv_path.exists():
        return keys
    with csv_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                keys.add(
                    (
                        row["video_path"],
                        int(row["start_frame"]),
                        int(row["end_frame"]),
                        int(row["clip_len"]),
                        row["label"],
                    )
                )
            except Exception:
                continue
    return keys


def append_index_row_csv(csv_path: Path, clip: ClipSpec) -> None:
    exists = csv_path.exists()
    with csv_path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "clip_id",
                "label",
                "video_path",
                "start_frame",
                "end_frame",
                "fps",
                "clip_len",
                "clip_path",
            ],
        )
        if not exists:
            writer.writeheader()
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


def append_index_row_jsonl(jsonl_path: Path, clip: ClipSpec) -> None:
    """
    JSON Lines: one JSON object per line for streaming/append-only logs. :contentReference[oaicite:6]{index=6}
    """
    jsonl_path.parent.mkdir(parents=True, exist_ok=True)
    with jsonl_path.open("a", encoding="utf-8") as f:
        f.write(
            json.dumps(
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
                },
                ensure_ascii=False,
            )
            + "\n"
        )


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


def clip_windows(
    event: VideoEvent, fps: float, clip_len: int, lead_sec: float
) -> List[Tuple[int, int]]:
    lead_frames = int(round(lead_sec * fps))
    start = max(0, int(round(event.start_frame)) - lead_frames)
    end = start + clip_len - 1
    return [(start, end)]


def negative_windows(
    total_frames: Optional[int],
    positives: List[Tuple[int, int]],
    clip_len: int,
    stride: int,
    max_count: Optional[int],
) -> List[Tuple[int, int]]:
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
            if max_count is not None and len(negatives) >= max_count:
                break
        frame += stride
    return negatives


def extract_clip(video_path: Path, start: int, end: int) -> np.ndarray:
    """Decode frames [start, end] inclusive and return numpy array."""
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
        raise RuntimeError(
            f"Decoded {len(frames)} frames, expected {expected} from {video_path}"
        )
    return np.stack(frames)


# ----------------------------- Core per-video


def build_clips_for_video(
    video_path: Path,
    json_root: Path,
    clip_lens: Sequence[int],
    lead_sec: float,
    stride: int,
    save_npy: bool,
    out_dir: Path,
    max_per_video: Optional[int],
    neg_pos_ratio: float,
    resume_keys: Optional[Set[Tuple[str, int, int, int, str]]] = None,
    dry_run: bool = False,
) -> Iterable[ClipSpec]:

    json_path = find_video_json(video_path, json_root)
    if json_path is None:
        print(f"[WARN] Video JSON not found for {video_path}")
        return []

    meta = load_video_metadata(json_path, video_path)

    yielded = 0
    for clip_len in clip_lens:
        positives = [
            window
            for event in meta.events
            if "fall" in event.name.lower()
            for window in clip_windows(event, meta.fps, clip_len, lead_sec)
        ]

        # Cap negatives to ratio
        max_negs = int(np.ceil(len(positives) * max(0.0, neg_pos_ratio)))
        negatives = negative_windows(
            meta.total_frames, positives, clip_len, stride, max_negs
        )

        for label, windows in (("fall", positives), ("nonfall", negatives)):
            for start_f, end_f in windows:
                key = (str(video_path), start_f, end_f, clip_len, label)
                if resume_keys is not None and key in resume_keys:
                    continue

                clip_id = str(uuid.uuid4())
                out_path = None
                if save_npy and not dry_run:
                    npy_file = out_dir / "clips" / label / f"{clip_id}.npy"
                    # resume: skip if exists & non-empty
                    if npy_file.exists() and npy_file.stat().st_size > 0:
                        out_path = npy_file
                    else:
                        clip_array = extract_clip(video_path, start_f, end_f)
                        atomic_save_npy(clip_array, npy_file)
                        out_path = npy_file

                yield ClipSpec(
                    clip_id=clip_id,
                    label=label,
                    video_path=video_path,
                    start_frame=start_f,
                    end_frame=end_f,
                    fps=meta.fps,
                    clip_len=clip_len,
                    out_path=out_path,
                    metadata={"source": label},
                )

                yielded += 1
                if max_per_video is not None and yielded >= max_per_video:
                    return


# ----------------------------- Main


def main() -> None:
    args = parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    csv_path = args.out / "index.csv"
    jsonl_path = args.out / "index.jsonl"

    # Load resume keys (if any)
    resume_keys = load_resume_keys(csv_path) if args.resume else None

    processed = 0
    for video_path in iter_videos(args.video_root):

        # Disk guard (per video)
        if disk_over_limit(args.out, args.disk_guard_pct):
            print(
                f"[ABORT] Disk usage >= {args.disk_guard_pct:.1f}% at {args.out}. Stopping safely."
            )
            break

        for clip in build_clips_for_video(
            video_path=video_path,
            json_root=args.video_json_root,
            clip_lens=args.clip_lens,
            lead_sec=args.lead_sec,
            stride=args.stride,
            save_npy=args.save_npy,
            out_dir=args.out,
            max_per_video=args.max_per_video,
            neg_pos_ratio=args.neg_pos_ratio,
            resume_keys=resume_keys,
            dry_run=args.dry_run,
        ):
            # Append to indexes
            if args.save_index and not args.dry_run:
                append_index_row_csv(csv_path, clip)
                append_index_row_jsonl(jsonl_path, clip)
                if resume_keys is not None:
                    resume_keys.add(
                        (
                            str(clip.video_path),
                            clip.start_frame,
                            clip.end_frame,
                            clip.clip_len,
                            clip.label,
                        )
                    )

        processed += 1

    print(
        f"[DONE] Processed {processed} videos. Index: {csv_path} / {jsonl_path}"
    )


if __name__ == "__main__":  # pragma: no cover
    main()


__all__ = [
    "ClipSpec",
    "clip_windows",
    "negative_windows",
    "build_clips_for_video",
]
