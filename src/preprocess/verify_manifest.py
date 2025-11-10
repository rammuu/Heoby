"""Utility to sanity-check a generated falldown manifest."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path
from typing import Iterable

import pandas as pd

LOGGER = logging.getLogger("preprocess.verify_manifest")
REQUIRED_COLUMNS = [
    "split",
    "media_type",
    "video_path",
    "image_path",
    "frame_idx",
    "t_sec",
    "label",
    "actor_id",
    "x",
    "y",
    "w",
    "h",
    "fps",
    "source_json",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path("data/processed/falldown/manifest.parquet"),
        help="Path to manifest (.parquet or .csv).",
    )
    parser.add_argument(
        "--sample-size",
        type=int,
        default=5,
        help="How many rows to print for inspection.",
    )
    parser.add_argument(
        "--max-path-checks",
        type=int,
        default=200,
        help="Verify that at most this many files referenced by the manifest exist on disk.",
    )
    return parser.parse_args()


def load_manifest(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(path)
    if path.suffix.lower() == ".parquet":
        return pd.read_parquet(path)
    if path.suffix.lower() in {".csv", ".txt"}:
        return pd.read_csv(path)
    raise ValueError(f"Unsupported manifest format: {path}")


def check_columns(df: pd.DataFrame) -> None:
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Manifest missing columns: {missing}")


def iter_paths(row: pd.Series) -> Iterable[Path]:
    if isinstance(row.get("video_path"), str) and row["video_path"]:
        yield Path(row["video_path"])
    if isinstance(row.get("image_path"), str) and row["image_path"]:
        yield Path(row["image_path"])


def verify_files(df: pd.DataFrame, max_checks: int) -> int:
    missing = 0
    checked = 0
    for _, row in df.iterrows():
        if checked >= max_checks:
            break
        for path in iter_paths(row):
            checked += 1
            if not path.exists():
                LOGGER.warning("Missing file referenced in manifest: %s", path)
                missing += 1
            if checked >= max_checks:
                break
    return missing


def main() -> None:
    args = parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    df = load_manifest(args.manifest)
    check_columns(df)
    LOGGER.info("Loaded manifest %s with %d rows", args.manifest, len(df))

    summary = df.groupby(["split", "media_type"]).size().reset_index(name="count")
    LOGGER.info("Row breakdown:")
    for _, row in summary.iterrows():
        LOGGER.info("  split=%s media=%s -> %s rows", row["split"], row["media_type"], row["count"])

    missing = verify_files(df, args.max_path_checks)
    if missing:
        LOGGER.warning("Detected %d missing file references (see warnings above).", missing)
    else:
        LOGGER.info("File existence check passed for %d references.", min(args.max_path_checks, len(df)))

    if args.sample_size > 0:
        LOGGER.info("Sample rows:")
        display_df = df.head(args.sample_size)
        try:
            from IPython.display import display  # type: ignore

            display(display_df)
        except Exception:
            LOGGER.info("\n%s", display_df.to_string(index=False))


if __name__ == "__main__":
    main()
