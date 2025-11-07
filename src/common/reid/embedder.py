"""Appearance embedding extraction for ReID."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional

import numpy as np
import torch
import torch.nn as nn


@dataclass
class EmbedderConfig:
    weights: Optional[str] = None
    device: str = "cuda:0"
    half: bool = False


class SimpleCNN(nn.Module):
    def __init__(self, embedding_dim: int = 128):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(3, 32, 3, stride=2, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.Conv2d(32, 64, 3, stride=2, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d((1, 1)),
        )
        self.fc = nn.Linear(64, embedding_dim)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        feats = self.net(x).flatten(1)
        emb = self.fc(feats)
        return torch.nn.functional.normalize(emb, dim=1)


class ReIDEmbedder:
    """Minimal appearance embedder. Replace with FastReID/Torchreid as needed."""

    def __init__(self, config: EmbedderConfig):
        self.config = config
        self.device = torch.device(config.device if torch.cuda.is_available() else "cpu")
        self.model = SimpleCNN().to(self.device)
        if config.weights and Path(config.weights).exists():
            state = torch.load(config.weights, map_location=self.device)
            self.model.load_state_dict(state)
        self.model.eval()

    @torch.no_grad()
    def embed(self, crops: Iterable[np.ndarray]) -> List[np.ndarray]:
        tensors = []
        for crop in crops:
            if crop is None:
                continue
            tensor = torch.from_numpy(crop).permute(2, 0, 1).float() / 255.0
            tensors.append(tensor)
        if not tensors:
            return []
        batch = torch.stack(tensors).to(self.device)
        emb = self.model(batch).cpu().numpy()
        return emb.tolist()
