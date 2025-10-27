"""Training entrypoints for detection / pose / tracking tasks."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, Iterable, Optional

import torch


@dataclass
class TrainingConfig:
    epochs: int
    learning_rate: float
    weight_decay: float = 1e-4
    grad_clip: Optional[float] = None


def train(
    model: torch.nn.Module,
    data_loader: Iterable,
    optimizer: torch.optim.Optimizer,
    loss_fn: Callable,
    cfg: TrainingConfig,
) -> Dict[str, float]:
    """Generic training loop stub."""
    model.train()
    metrics: Dict[str, float] = {}
    for epoch in range(cfg.epochs):
        epoch_loss = 0.0
        for batch in data_loader:
            optimizer.zero_grad(set_to_none=True)
            outputs = model(**batch)
            loss = loss_fn(outputs, batch["targets"])
            loss.backward()
            if cfg.grad_clip is not None:
                torch.nn.utils.clip_grad_norm_(model.parameters(), cfg.grad_clip)
            optimizer.step()
            epoch_loss += float(loss.item())
        metrics[f"loss_epoch_{epoch}"] = epoch_loss / max(len(data_loader), 1)
    return metrics
