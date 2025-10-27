import numpy as np

from src.data.loaders import chunked


def test_chunked_groups_frames():
    frames = [np.zeros((2, 2, 3), dtype=np.uint8) for _ in range(5)]
    chunks = list(chunked(frames, size=2))
    assert len(chunks) == 3
    assert all(len(chunk) <= 2 for chunk in chunks)
