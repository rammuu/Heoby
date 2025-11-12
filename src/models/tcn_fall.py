"""Temporal CNN (TCN) model for fall vs non-fall classification."""

from __future__ import annotations

import torch
import torch.nn as nn


class TemporalBlock(nn.Module):
    def __init__(self, in_channels: int, out_channels: int, kernel_size: int, dilation: int, dropout: float = 0.1):
        super().__init__()
        padding = (kernel_size - 1) * dilation // 2
        self.net = nn.Sequential(
            nn.Conv1d(in_channels, out_channels, kernel_size, padding=padding, dilation=dilation),
            nn.BatchNorm1d(out_channels),
            nn.ReLU(inplace=True),
            nn.Dropout(dropout),
            nn.Conv1d(out_channels, out_channels, kernel_size, padding=padding, dilation=dilation),
            nn.BatchNorm1d(out_channels),
            nn.ReLU(inplace=True),
            nn.Dropout(dropout),
        )
        self.downsample = nn.Conv1d(in_channels, out_channels, 1) if in_channels != out_channels else nn.Identity()
        self.relu = nn.ReLU(inplace=True)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out = self.net(x)
        return self.relu(out + self.downsample(x))


class FrameEncoder(nn.Module):
    """Lightweight ConvNet to reduce spatial dimensions before temporal modeling."""

    def __init__(self, in_channels: int = 3, embed_dim: int = 128):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Conv2d(in_channels, 32, kernel_size=3, stride=2, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.Conv2d(32, 64, kernel_size=3, stride=2, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.Conv2d(64, embed_dim, kernel_size=3, stride=2, padding=1),
            nn.BatchNorm2d(embed_dim),
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d((1, 1)),
        )

    def forward(self, frames: torch.Tensor) -> torch.Tensor:
        # frames: (B, C, T, H, W)
        b, c, t, h, w = frames.shape
        frames = frames.reshape(b * t, c, h, w)
        feats = self.encoder(frames)  # (B*T, embed_dim, 1, 1)
        feats = feats.view(b, t, -1).permute(0, 2, 1)  # (B, embed_dim, T)
        return feats


class FallTemporalCNN(nn.Module):
    def __init__(self, in_channels: int = 3, embed_dim: int = 128, num_layers: int = 3, kernel_size: int = 3):
        super().__init__()
        self.encoder = FrameEncoder(in_channels=in_channels, embed_dim=embed_dim)
        layers = []
        channels = embed_dim
        for i in range(num_layers):
            dilation = 2**i
            layers.append(TemporalBlock(channels, channels, kernel_size=kernel_size, dilation=dilation))
        self.tcn = nn.Sequential(*layers)
        self.classifier = nn.Sequential(
            nn.AdaptiveAvgPool1d(1),
            nn.Flatten(),
            nn.Linear(channels, 1),
        )

    def forward(self, clip: torch.Tensor) -> torch.Tensor:
        """
        Args:
            clip: Tensor of shape (B, C, T, H, W)
        Returns:
            logits: shape (B, 1)
        """
        feats = self.encoder(clip)
        tcn_out = self.tcn(feats)
        logits = self.classifier(tcn_out)
        return logits.squeeze(1)
