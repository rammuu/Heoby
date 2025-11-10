
#!/usr/bin/env python3

"""
build_clips.py
---------------
A robust CLI to slice video clips (and optional frames) from longer videos.

Features:
- Accepts annotations in CSV or JSON. CSV columns: video,start,end,label
  - `video`: path to the source video file (absolute or relative to --video-root)
  - `start`, `end`: start and end time; can be seconds (int/float) or HH:MM:SS(.ms)
  - `label`: (optional) label name, e.g., "falldown"
- Can filter by labels (e.g., --labels falldown,normal)
- Generates negative/background clips by sampling gaps (optional)
- Optional sliding-window mode when no annotations are available (--window-sec / --stride-sec)
- Parallel extraction with ThreadPoolExecutor
- Uses ffmpeg/ffprobe via subprocess (must be installed and on PATH)

Examples:
  # From CSV annotations (seconds) and keep only 'falldown' label
  python build_clips.py \
      --ann annotations.csv --ann-format csv \
      --video-root /data/videos \
      --out /data/clips \
      --labels falldown \
      --workers 6

  # From JSON annotations and also create background clips
  python build_clips.py \
      --ann ann.json --ann-format json \
      --video-root /data/videos --out /data/clips \
      --labels falldown,normal --bg-per-video 3

  # Sliding-window if you don't have annotations
  python build_clips.py \
      --video-root /data/videos --out /data/clips \
      --window-sec 6 --stride-sec 3

Notes:
- Requires: ffmpeg, ffprobe in PATH.
- On errors, the script logs the failed item and continues.
"""
import argparse
import csv
import json
import os
import re
import shlex
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Iterable, Dict, Any, Tuple

# Optional tqdm
try:
    from tqdm import tqdm
except Exception:  # pragma: no cover
    tqdm = None


TIME_RE = re.compile(r"^\d{1,2}:\d{2}:\d{2}(?:\.\d+)?$")


def parse_time_to_seconds(val: str | float | int) -> float:
    """Parse seconds or HH:MM:SS(.ms) into float seconds."""
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip()
    if s.isdigit():
        return float(int(s))
    if re.match(r"^\d+(\.\d+)?$", s):
        return float(s)
    if TIME_RE.match(s):
        parts = s.split(":")
        h, m, sec = int(parts[0]), int(parts[1]), float(parts[2])
        return h * 3600 + m * 60 + sec
    raise ValueError(f"Unrecognized time format: {val!r}")


def ffprobe_duration(video_path: Path, ffprobe_bin: str = "ffprobe") -> Optional[float]:
    """Retrieve duration (in seconds) of a video using ffprobe."""
    cmd = [
        ffprobe_bin,
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(video_path),
    ]
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True)
        return float(out.strip())
    except Exception as e:
        print(f"[WARN] ffprobe failed for {video_path}: {e}")
        return None


def safe_mkdir(p: Path):
    p.mkdir(parents=True, exist_ok=True)


def run_cmd(cmd: List[str]) -> Tuple[int, str]:
    """Run a command, return (returncode, message)."""
    try:
        completed = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if completed.returncode != 0:
            return completed.returncode, completed.stderr.strip() or completed.stdout.strip()
        return 0, completed.stdout.strip()
    except Exception as e:
        return 1, str(e)


@dataclass
class ClipItem:
    src: Path
    start: float
    end: float
    label: str
    dst: Path


def build_ffmpeg_cmd(src: Path, start: float, end: float, dst: Path, ffmpeg_bin: str = "ffmpeg", fast: bool = True, reencode: bool = False, vcodec: str = "libx264", acodec: str = "aac") -> List[str]:
    """
    Construct ffmpeg command.
    - fast copy: use -ss before -i and -c copy (fast but can be less accurate for non-keyframe trims)
    - accurate: put -ss after -i and re-encode
    """
    duration = max(0.0, end - start)
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not reencode:
        # keyframe-fast path
        return [
            ffmpeg_bin, "-y",
            "-ss", f"{start:.3f}",
            "-i", str(src),
            "-t", f"{duration:.3f}",
            "-c", "copy",
            str(dst),
        ]
    else:
        # accurate but slower
        return [
            ffmpeg_bin, "-y",
            "-ss", f"{start:.3f}",
            "-i", str(src),
            "-t", f"{duration:.3f}",
            "-c:v", vcodec,
            "-c:a", acodec,
            str(dst),
        ]


def read_annotations_csv(path: Path) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    with path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append({k.strip(): v.strip() for k, v in row.items()})
    if not rows:
        print(f"[WARN] No rows in CSV: {path}")
    return rows


def read_annotations_json(path: Path) -> List[Dict[str, Any]]:
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    # Accept either list[dict] or {"items": [...]} or {"annotations":[...]}
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("items", "annotations", "clips"):
            if key in data and isinstance(data[key], list):
                return data[key]
    raise ValueError("Unsupported JSON schema. Expect list of {video,start,end,label}.")


def normalize_rows(rows: List[Dict[str, Any]], video_root: Path, labels: Optional[List[str]]) -> List[Dict[str, Any]]:
    norm = []
    for r in rows:
        video = r.get("video") or r.get("file") or r.get("path") or r.get("video_path")
        start = r.get("start")
        end = r.get("end")
        label = (r.get("label") or r.get("class") or r.get("tag") or "clip").strip()
        if video is None or start is None or end is None:
            print(f"[SKIP] Missing video/start/end in row: {r}")
            continue
        try:
            s = parse_time_to_seconds(start)
            e = parse_time_to_seconds(end)
        except Exception as ex:
            print(f"[SKIP] Time parse error in row {r}: {ex}")
            continue
        src = (video_root / video).resolve() if not Path(video).is_absolute() else Path(video).resolve()
        if labels and label not in labels:
            continue
        if not src.exists():
            print(f"[SKIP] Source not found: {src}")
            continue
        if e <= s:
            print(f"[SKIP] end<=start in row: {r}")
            continue
        norm.append({"src": src, "start": s, "end": e, "label": label})
    return norm


def make_negative_windows(duration: float, used_segments: List[Tuple[float, float]], window_sec: float, max_count: int) -> List[Tuple[float, float]]:
    """
    Create non-overlapping negative windows that don't intersect with used_segments.
    Very simple sampler: place windows at strides of window_sec starting from 0.
    """
    neg = []
    cur = 0.0
    def intersects(a: Tuple[float, float], b: Tuple[float, float]) -> bool:
        return not (a[1] <= b[0] or a[0] >= b[1])

    while cur + window_sec <= duration and len(neg) < max_count:
        candidate = (cur, cur + window_sec)
        ok = True
        for seg in used_segments:
            if intersects(candidate, seg):
                ok = False
                break
        if ok:
            neg.append(candidate)
        cur += window_sec
    return neg


def sliding_windows(duration: float, window_sec: float, stride_sec: float) -> List[Tuple[float, float]]:
    out = []
    cur = 0.0
    while cur + window_sec <= duration:
        out.append((cur, cur + window_sec))
        cur += stride_sec
    return out


def main():
    ap = argparse.ArgumentParser(description="Slice clips (and optionally background) from videos using ffmpeg.")
    ap.add_argument("--ann", type=Path, default=None, help="Annotation file (CSV/JSON). If omitted, use sliding-window mode.")
    ap.add_argument("--ann-format", choices=["csv", "json"], default=None, help="Force the annotation format.")
    ap.add_argument("--video-root", type=Path, required=True, help="Root directory containing source videos.")
    ap.add_argument("--out", type=Path, required=True, help="Output directory for clips. Will create subfolders per label.")
    ap.add_argument("--labels", type=str, default=None, help="Comma-separated labels to KEEP (filter).")
    ap.add_argument("--bg-per-video", type=int, default=0, help="How many background clips to generate per source video (requires ffprobe).")
    ap.add_argument("--bg-label", type=str, default="background", help="Label name for background clips.")
    ap.add_argument("--window-sec", type=float, default=None, help="(No-annotation mode) Window length in seconds.")
    ap.add_argument("--stride-sec", type=float, default=None, help="(No-annotation mode) Stride length in seconds.")
    ap.add_argument("--reencode", action="store_true", help="Re-encode instead of fast copy for accurate cutting.")
    ap.add_argument("--ffmpeg-bin", type=str, default="ffmpeg", help="ffmpeg binary name/path.")
    ap.add_argument("--ffprobe-bin", type=str, default="ffprobe", help="ffprobe binary name/path.")
    ap.add_argument("--workers", type=int, default=4, help="Parallel workers.")
    ap.add_argument("--ext", type=str, default=".mp4", help="Clip file extension.")
    args = ap.parse_args()

    labels = [s.strip() for s in args.labels.split(",")] if args.labels else None
    args.out.mkdir(parents=True, exist_ok=True)

    # Collect clip items
    items: List[ClipItem] = []

    if args.ann is not None:
        if not args.ann.exists():
            print(f"[ERROR] Annotation file not found: {args.ann}")
            sys.exit(1)
        # Read rows
        if args.ann_format is None:
            if args.ann.suffix.lower() == ".csv":
                rows = read_annotations_csv(args.ann)
            elif args.ann.suffix.lower() == ".json":
                rows = read_annotations_json(args.ann)
            else:
                print("[ERROR] Please set --ann-format {csv|json} for non-standard extensions.")
                sys.exit(1)
        else:
            rows = read_annotations_csv(args.ann) if args.ann_format == "csv" else read_annotations_json(args.ann)

        norm_rows = normalize_rows(rows, args.video_root, labels)

        # Group by src to optionally create backgrounds
        by_src: Dict[Path, List[Tuple[float, float, str]]] = {}
        for r in norm_rows:
            by_src.setdefault(r["src"], []).append((r["start"], r["end"], r["label"]))

        for src, segs in by_src.items():
            # Build positive items
            for idx, (s, e, label) in enumerate(segs):
                dst_dir = args.out / label
                safe_mkdir(dst_dir)
                dst = dst_dir / f"{src.stem}_{int(s*1000):010d}_{int(e*1000):010d}{args.ext}"
                items.append(ClipItem(src=src, start=s, end=e, label=label, dst=dst))

            # Backgrounds
            if args.bg_per_video > 0:
                dur = ffprobe_duration(src, args.ffprobe_bin)
                if dur:
                    used = [(s, e) for (s, e, _l) in segs]
                    negs = make_negative_windows(dur, used, window_sec=max(1.0, min(6.0, max(e-s for (s,e,_l) in segs))), max_count=args.bg_per_video)
                    for i, (s, e) in enumerate(negs):
                        label = args.bg_label
                        dst_dir = args.out / label
                        safe_mkdir(dst_dir)
                        dst = dst_dir / f"{src.stem}_bg_{int(s*1000):010d}_{int(e*1000):010d}{args.ext}"
                        items.append(ClipItem(src=src, start=s, end=e, label=label, dst=dst))
                else:
                    print(f"[WARN] Skip backgrounds for {src} (no duration).")

    else:
        # Sliding-window mode
        if args.window_sec is None or args.stride_sec is None:
            print("[ERROR] Sliding-window mode requires --window-sec and --stride-sec when --ann is omitted.")
            sys.exit(1)

        # Enumerate videos
        videos = [p for p in Path(args.video_root).rglob("*") if p.suffix.lower() in {".mp4", ".mov", ".mkv", ".avi"}]
        if not videos:
            print(f"[ERROR] No videos found under {args.video_root}")
            sys.exit(1)

        for v in videos:
            dur = ffprobe_duration(v, args.ffprobe_bin)
            if dur is None:
                print(f"[WARN] Can't get duration for {v}, skipping.")
                continue
            win = sliding_windows(dur, args.window_sec, args.stride_sec)
            for idx, (s, e) in enumerate(win):
                label = "window"
                dst_dir = args.out / label
                safe_mkdir(dst_dir)
                dst = dst_dir / f"{v.stem}_{int(s*1000):010d}_{int(e*1000):010d}{args.ext}"
                items.append(ClipItem(src=v, start=s, end=e, label=label, dst=dst))

    if not items:
        print("[WARN] No clips to create. Check inputs.")
        return

    print(f"[INFO] Extracting {len(items)} clips to: {args.out}")

    def worker(it: ClipItem) -> Tuple[ClipItem, bool, str]:
        cmd = build_ffmpeg_cmd(it.src, it.start, it.end, it.dst, ffmpeg_bin=args.ffmpeg_bin, reencode=args.reencode)
        rc, msg = run_cmd(cmd)
        return it, (rc == 0 and it.dst.exists()), msg

    futures = []
    bar = None
    total = len(items)
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        for it in items:
            futures.append(ex.submit(worker, it))
        if tqdm:
            bar = tqdm(total=total, desc="Clipping", unit="clip")

        ok, fail = 0, 0
        for fut in as_completed(futures):
            it, success, msg = fut.result()
            if success:
                ok += 1
            else:
                fail += 1
                print(f"[FAIL] {it.src.name} [{it.start:.2f}-{it.end:.2f}] -> {it.dst}: {msg}")
            if bar:
                bar.update(1)

        if bar:
            bar.close()

    print(f"[DONE] Success: {ok}, Failed: {fail}")
    if fail > 0:
        print("[HINT] If timing seems off, try --reencode for accurate cuts (slower).")

if __name__ == "__main__":
    main()
