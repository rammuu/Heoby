"""Loss helpers for fall detection models."""

from __future__ import annotations

import torch
import torch.nn as nn


class BalancedBCEWithLogits(nn.Module):
    """BCE with optional positive class weighting."""

    def __init__(self, pos_weight: float = 1.0):
        super().__init__()
        if pos_weight != 1.0:
            self.register_buffer("pos_weight", torch.tensor(pos_weight, dtype=torch.float32))
            self.loss = nn.BCEWithLogitsLoss(pos_weight=self.pos_weight)
        else:
            self.register_buffer("pos_weight", torch.tensor(1.0, dtype=torch.float32))
            self.loss = nn.BCEWithLogitsLoss()

    def forward(self, logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
        return self.loss(logits, targets)


__all__ = ["BalancedBCEWithLogits"]
