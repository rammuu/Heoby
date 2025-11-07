from pathlib import Path
import numpy as np

from src.training.dataset_tcn import ClipDataset, load_index


def test_load_index_and_dataset(tmp_path: Path) -> None:
    clip_path = tmp_path / "clip.npy"
    np.save(clip_path, np.zeros((32, 8, 8, 3), dtype=np.uint8))
    csv_path = tmp_path / "index.csv"
    csv_path.write_text(
        "clip_id,label,video_path,start_frame,end_frame,fps,clip_len,clip_path\n"
        f"c1,fall,{clip_path},0,31,30,32,{clip_path}\n",
        encoding="utf-8",
    )
    records = load_index(csv_path)
    dataset = ClipDataset(records, resize_hw=(8, 8))
    clip, label = dataset[0]
    assert clip.shape[1] == 32  # T dimension
    assert label.item() == 1.0
