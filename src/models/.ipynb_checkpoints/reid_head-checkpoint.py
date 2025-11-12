"""Simple ReID embedding head placeholder."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List

import numpy as np
import torch
import torch.nn as nn


@dataclass
class ReIDConfig:
    weights: str
    embedding_dim: int = 256
    device: str = "cuda:0"
    half: bool = False


class SimpleReIDHead(nn.Module):
    """Lightweight embedding extractor built on a torchvision backbone."""

    def __init__(self, config: ReIDConfig):
        super().__init__()
        self.config = config
        self.backbone = self._build_backbone(config.embedding_dim)
        self.to(config.device)
        if config.half and torch.cuda.is_available():
            self.half()

        weights_path = Path(config.weights)
        if weights_path.exists():
            state_dict = torch.load(weights_path, map_location=config.device)
            self.load_state_dict(state_dict)

    def _build_backbone(self, embedding_dim: int) -> nn.Module:
        class L2Normalize(nn.Module):
            def forward(self, x: torch.Tensor) -> torch.Tensor:
                return torch.nn.functional.normalize(x, dim=-1)

        return nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=3, stride=2, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d((1, 1)),
            nn.Flatten(),
            nn.Linear(32, embedding_dim),
            L2Normalize(),
        )

    @torch.no_grad()
    def forward(self, crops: torch.Tensor) -> torch.Tensor:
        return self.backbone(crops)

    @torch.no_grad()
    def embed(self, crops: Iterable[np.ndarray]) -> List[np.ndarray]:
        tensors = [
            torch.from_numpy(crop).permute(2, 0, 1).float().unsqueeze(0) / 255.0
            for crop in crops
        ]
        if not tensors:
            return []

        batch = torch.cat(tensors).to(self.config.device)
        if self.config.half:
            batch = batch.half()
        embeddings = self.forward(batch)
        return [row for row in embeddings.cpu().numpy()]
