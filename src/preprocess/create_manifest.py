"""Create a flat manifest for the AI-Hub falldown dataset."""

from __future__ import annotations

import argparse
import json
import logging
import math
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import re

import pandas as pd

LOGGER = logging.getLogger("preprocess.create_manifest")


@dataclass
class ManifestRow:
    split: str
    media_type: str
    video_path: Optional[str]
    image_path: Optional[str]
    frame_idx: Optional[int]
    t_sec: Optional[float]
    label: Optional[str]
    actor_id: Optional[str]
    x: Optional[float]
    y: Optional[float]
    w: Optional[float]
    h: Optional[float]
    fps: Optional[float]
    source_json: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--raw-root",
        type=Path,
        default=Path("data/111.시니어_이상행동_모니터링_데이터"),
        help="Root directory that contains 01.데이터/{1.Training,2.Validation,...}",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed/falldown/manifest.parquet"),
        help="Destination manifest path (Parquet).",
    )
    parser.add_argument(
        "--ffprobe-bin",
        type=str,
        default="ffprobe",
        help="ffprobe binary used to fetch FPS metadata.",
    )
    parser.add_argument(
        "--include-images",
        action="store_true",
        help="If set, also scan 이미지_* directories for per-frame annotations.",
    )
    parser.add_argument(
        "--splits",
        type=str,
        nargs="*",
        default=["1.Training", "2.Validation"],
        help="Split folders (under 01.데이터) to process.",
    )
    parser.add_argument(
        "--log-level",
        type=str,
        default="INFO",
        help="Logging level (DEBUG, INFO, WARNING, ...).",
    )
    return parser.parse_args()


_VARIANT_SUFFIX = re.compile(r"_[0-9]{3,}_add$", re.IGNORECASE)


def _normalize_segment(name: str) -> str:
    lowered = name.lower()
    if lowered.endswith("_add"):
        name = _VARIANT_SUFFIX.sub("", name)
        if name.lower().endswith("_add"):
            name = name[: -len("_add")]
    return name


def _iter_children(parent: Path, expect_dir: bool):
    try:
        for child in parent.iterdir():
            if expect_dir and not child.is_dir():
                continue
            if not expect_dir and not child.is_file():
                continue
            yield child
    except FileNotFoundError:
        return


def resolve_with_variants(root: Path, relative: Path) -> Optional[Path]:
    candidate = root / relative
    if candidate.exists():
        return candidate
    parts = list(relative.parts)
    current = root
    for idx, part in enumerate(parts):
        is_last = idx == len(parts) - 1
        next_path = current / part
        if next_path.exists():
            current = next_path
            continue
        normalized = _normalize_segment(part)
        match = None
        for child in _iter_children(current, expect_dir=not is_last):
            if (
                child.name == part
                or _normalize_segment(child.name) == normalized
            ):
                match = child
                break
        if match is None:
            return None
        current = match
    return current if current.exists() else None


def build_video_index(video_root: Path) -> Dict[str, List[Path]]:
    index: Dict[str, List[Path]] = {}
    for pattern in ("*.mp4", "*.MP4"):
        for path in video_root.rglob(pattern):
            index.setdefault(path.name.lower(), []).append(path)
    return index


def lookup_video_by_name(
    rel_path: Path, index: Dict[str, List[Path]]
) -> Optional[Path]:
    name = rel_path.name.lower()
    matches = index.get(name)
    if not matches:
        return None
    if len(matches) == 1:
        return matches[0]
    target_parent = rel_path.parent.name.lower() if rel_path.parent.name else ""
    for candidate in matches:
        cand_parent = (
            candidate.parent.name.lower() if candidate.parent.name else ""
        )
        if target_parent and cand_parent == target_parent:
            return candidate
    return matches[0]


def _coerce_float(value: object) -> Optional[float]:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _coerce_int(value: object) -> Optional[int]:
    fval = _coerce_float(value)
    if fval is None or math.isnan(fval):
        return None
    return int(round(fval))


def detect_fps(video_path: Path, ffprobe_bin: str) -> Optional[float]:
    try:
        proc = subprocess.run(
            [
                ffprobe_bin,
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=r_frame_rate",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(video_path),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None
    rate = proc.stdout.strip()
    if not rate:
        return None
    if "/" in rate:
        num, denom = rate.split("/", 1)
        try:
            return float(num) / float(denom)
        except ZeroDivisionError:
            return None
    return _coerce_float(rate)


def _extract_event_list(payload: object) -> List[Dict]:
    candidates: Sequence = []
    if isinstance(payload, dict):
        obj = payload.get("object")
        if isinstance(obj, list):
            return obj
        for key in ("annotations", "events", "actions", "labels", "segments"):
            node = payload.get(key)
            if isinstance(node, list):
                return node
            if isinstance(node, dict):
                nested = _extract_event_list(node)
                if nested:
                    return nested
        data_node = payload.get("data")
        if isinstance(data_node, dict):
            return _extract_event_list(data_node)
    elif isinstance(payload, list):
        candidates = payload
    return list(candidates) if candidates else []


def _extract_frame_annotations(payload: object) -> List[Dict]:
    if isinstance(payload, dict):
        if isinstance(payload.get("annotations"), list):
            return payload["annotations"]
        obj = payload.get("object")
        if isinstance(obj, list):
            return obj
        if isinstance(payload.get("objects"), list):
            return payload["objects"]
        data_node = payload.get("data")
        if isinstance(data_node, dict):
            return _extract_frame_annotations(data_node)
    elif isinstance(payload, list):
        return payload
    return []


def _extract_bbox(
    entry: Dict,
) -> Tuple[Optional[float], Optional[float], Optional[float], Optional[float]]:
    cand = (
        entry.get("bbox")
        or entry.get("box")
        or entry.get("rect")
        or entry.get("points")
    )
    if isinstance(cand, dict):
        x = _coerce_float(cand.get("x") or cand.get("left"))
        y = _coerce_float(cand.get("y") or cand.get("top"))
        w = _coerce_float(cand.get("w") or cand.get("width"))
        h = _coerce_float(cand.get("h") or cand.get("height"))
        if w is None and cand.get("right") is not None and x is not None:
            w = _coerce_float(cand.get("right")) - x
        if h is None and cand.get("bottom") is not None and y is not None:
            h = _coerce_float(cand.get("bottom")) - y
        return x, y, w, h
    if isinstance(cand, (list, tuple)) and len(cand) >= 4:
        return tuple(_coerce_float(cand[i]) for i in range(4))  # type: ignore
    # Sometimes coordinates stored flat on entry.
    return (
        _coerce_float(entry.get("x")),
        _coerce_float(entry.get("y")),
        _coerce_float(entry.get("w")),
        _coerce_float(entry.get("h")),
    )


def _parse_time_from_name(name: str) -> Optional[float]:
    if "__" not in name:
        return None
    suffix = name.split("__")[-1]
    if suffix.endswith(("s", "sec", "secs")):
        suffix = suffix.rstrip("secs").rstrip("sec").rstrip("s")
    suffix = suffix.replace("_", "")
    return _coerce_float(suffix)


def _infer_split_name(folder_name: str) -> str:
    if folder_name.startswith("1."):
        return "train"
    if folder_name.startswith("2."):
        return "val"
    if folder_name.startswith("3."):
        return "test"
    return folder_name


def parse_video_json(
    json_path: Path, video_path: Path, split: str, ffprobe_bin: str
) -> List[ManifestRow]:
    try:
        payload = json.loads(json_path.read_text(encoding="utf-8"))
    except Exception as exc:
        LOGGER.warning("Failed to read %s: %s", json_path, exc)
        return []

    info = payload
    if isinstance(payload.get("annotations"), dict):
        info = payload["annotations"]

    def _lookup(meta: Dict, key: str) -> Optional[float]:
        return _coerce_float(meta.get(key)) if isinstance(meta, dict) else None

    fps = (
        _lookup(info, "fps")
        or _lookup(info, "FPS")
        or _lookup(info, "frameRate")
        or _lookup(info, "framesPerSecond")
        or _lookup(payload, "fps")
        or _lookup(payload, "FPS")
        or _lookup(payload, "frameRate")
        or _lookup(payload, "framesPerSecond")
    )
    if fps is None:
        fps = detect_fps(video_path, ffprobe_bin)

    rows: List[ManifestRow] = []
    for entry in _extract_event_list(info):
        label = (
            entry.get("label")
            or entry.get("actionName")
            or entry.get("event")
            or entry.get("behavior")
        )
        actor = (
            entry.get("actor") or entry.get("actorId") or entry.get("trackId")
        )
        start = _coerce_int(
            entry.get("start")
            or entry.get("startFrame")
            or entry.get("start_frame")
            or entry.get("startFrameIndex")
        )
        start_pos = _coerce_float(
            entry.get("startPosition") or entry.get("startTime")
        )
        # Some entries expose direct time.
        t_sec = _coerce_float(
            entry.get("time") or entry.get("timestamp") or start_pos
        )
        if t_sec is None and start is not None and fps:
            t_sec = start / fps if fps else None
        x, y, w, h = _extract_bbox(entry)
        rows.append(
            ManifestRow(
                split=split,
                media_type="video_event",
                video_path=str(video_path),
                image_path=None,
                frame_idx=start,
                t_sec=t_sec,
                label=str(label) if label is not None else None,
                actor_id=str(actor) if actor is not None else None,
                x=x,
                y=y,
                w=w,
                h=h,
                fps=fps,
                source_json=str(json_path),
            )
        )
    return rows


def parse_frame_json(
    json_path: Path, image_path: Path, split: str
) -> List[ManifestRow]:
    try:
        payload = json.loads(json_path.read_text(encoding="utf-8"))
    except Exception as exc:
        LOGGER.warning("Failed to read %s: %s", json_path, exc)
        return []

    frame_level = _coerce_int(
        payload.get("frame")
        or payload.get("frameIndex")
        or payload.get("keyFrame")
        or payload.get("frame_id")
    )
    t_sec = (
        _coerce_float(payload.get("time"))
        or _coerce_float(payload.get("timestamp"))
        or _parse_time_from_name(json_path.stem)
    )

    rows: List[ManifestRow] = []
    annotations = _extract_frame_annotations(payload)
    if (
        not annotations
        and isinstance(payload, dict)
        and isinstance(payload.get("annotations"), dict)
    ):
        annotations = list(payload["annotations"].values())  # type: ignore

    for ann in annotations:
        label = ann.get("label") or ann.get("category") or ann.get("class")
        if isinstance(label, dict):
            label = label.get("name") or label.get("value")
        actor = ann.get("actor") or ann.get("actorId") or ann.get("trackId")
        if actor is None and isinstance(ann.get("attributes"), dict):
            actor = ann["attributes"].get("actor")
        x, y, w, h = _extract_bbox(ann)
        rows.append(
            ManifestRow(
                split=split,
                media_type="frame",
                video_path=None,
                image_path=str(image_path),
                frame_idx=_coerce_int(ann.get("frame") or frame_level),
                t_sec=_coerce_float(ann.get("time") or t_sec),
                label=str(label) if label is not None else None,
                actor_id=str(actor) if actor is not None else None,
                x=x,
                y=y,
                w=w,
                h=h,
                fps=None,
                source_json=str(json_path),
            )
        )
    return rows


def collect_image_pairs(split_dir: Path) -> List[Tuple[Path, Path]]:
    data_candidates = sorted(
        p for p in (split_dir / "원천데이터").glob("이미지*") if p.is_dir()
    )
    label_candidates = sorted(
        p for p in (split_dir / "라벨링데이터").glob("이미지*") if p.is_dir()
    )
    pairs: List[Tuple[Path, Path]] = []
    if not data_candidates or not label_candidates:
        return pairs
    data_map: Dict[str, Path] = {}
    for data_root in data_candidates:
        data_map.setdefault(_normalize_segment(data_root.name), data_root)
    for label_root in label_candidates:
        key = _normalize_segment(label_root.name)
        data_root = data_map.get(key)
        if data_root is None:
            LOGGER.warning("No matching image data root for %s", label_root)
            continue
        pairs.append((data_root, label_root))
    return pairs


def infer_image_path(
    image_data_root: Path, label_root: Path, json_path: Path
) -> Optional[Path]:
    try:
        rel = json_path.relative_to(label_root)
    except ValueError:
        return None
    for ext in (".jpg", ".jpeg", ".png", ".JPG", ".PNG"):
        rel_with_ext = rel.with_suffix(ext)
        candidate = resolve_with_variants(image_data_root, rel_with_ext)
        if candidate is not None and candidate.exists():
            return candidate
    return None


def build_manifest(args: argparse.Namespace) -> List[ManifestRow]:
    rows: List[ManifestRow] = []
    data_root = args.raw_root / "01.데이터"
    if not data_root.exists():
        raise FileNotFoundError(f"Expected folder not found: {data_root}")

    for split_folder in args.splits:
        split_dir = data_root / split_folder
        if not split_dir.exists():
            LOGGER.warning("Skip missing split dir: %s", split_dir)
            continue
        split_name = _infer_split_name(split_folder)
        LOGGER.info("Processing split=%s (%s)", split_name, split_dir)

        video_root = split_dir / "원천데이터" / "동영상"
        video_ann_root = split_dir / "라벨링데이터" / "동영상"
        if video_root.exists() and video_ann_root.exists():
            video_index = build_video_index(video_root)
            for json_path in video_ann_root.rglob("*.json"):
                rel = json_path.relative_to(video_ann_root)
                rel_mp4 = rel.with_suffix(".mp4")
                video_path = resolve_with_variants(video_root, rel_mp4)
                if video_path is None:
                    rel_mp4_upper = rel.with_suffix(".MP4")
                    video_path = resolve_with_variants(
                        video_root, rel_mp4_upper
                    )
                if video_path is None:
                    video_path = lookup_video_by_name(rel_mp4, video_index)
                if video_path is None:
                    LOGGER.debug("Missing video for %s", json_path)
                    continue
                rows.extend(
                    parse_video_json(
                        json_path, video_path, split_name, args.ffprobe_bin
                    )
                )
        else:
            LOGGER.warning("Video roots not found for %s", split_dir)

        if args.include_images:
            for image_data_root, label_root in collect_image_pairs(split_dir):
                LOGGER.info("Scanning frame annotations under %s", label_root)
                for json_path in label_root.rglob("*.json"):
                    image_path = infer_image_path(
                        image_data_root, label_root, json_path
                    )
                    if image_path is None:
                        LOGGER.debug("Missing paired image for %s", json_path)
                        continue
                    rows.extend(
                        parse_frame_json(json_path, image_path, split_name)
                    )

    return rows


def write_manifest(rows: List[ManifestRow], output_path: Path) -> Path:
    if not rows:
        raise RuntimeError("No rows collected; cannot write manifest.")
    df = pd.DataFrame([asdict(row) for row in rows])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.suffix.lower() != ".parquet":
        df.to_parquet(output_path, index=False)
        return output_path
    try:
        df.to_parquet(output_path, index=False)
        LOGGER.info("Wrote %d rows -> %s", len(df), output_path)
        return output_path
    except Exception as exc:
        LOGGER.warning("Parquet write failed (%s). Falling back to CSV.", exc)
        csv_path = output_path.with_suffix(".csv")
        df.to_csv(csv_path, index=False)
        LOGGER.info("Wrote %d rows -> %s", len(df), csv_path)
        return csv_path


def main() -> None:
    args = parse_args()
    log_level = getattr(logging, args.log_level.upper(), logging.INFO)
    logging.basicConfig(level=log_level, format="%(levelname)s %(message)s")
    rows = build_manifest(args)
    out_path = write_manifest(rows, args.output)
    LOGGER.info("Manifest saved to %s (%d rows)", out_path, len(rows))


if __name__ == "__main__":
    main()
