"""Export the trained TCN classifier to ONNX."""

from __future__ import annotations

import argparse
from pathlib import Path

import torch

from .tcn_fall import FallTemporalCNN


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export TCN classifier to ONNX")
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--clip-len", type=int, default=32)
    parser.add_argument("--height", type=int, default=112)
    parser.add_argument("--width", type=int, default=112)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = FallTemporalCNN().to(device)
    checkpoint = torch.load(args.checkpoint, map_location=device)
    model.load_state_dict(checkpoint["model"])
    model.eval()

    dummy = torch.randn(1, 3, args.clip_len, args.height, args.width, device=device)
    torch.onnx.export(
        model,
        dummy,
        args.output,
        input_names=["clip"],
        output_names=["logits"],
        opset_version=13,
        dynamic_axes={"clip": {0: "batch", 2: "time"}},
    )
    print(f"Exported ONNX to {args.output}")


if __name__ == "__main__":  # pragma: no cover
    main()
