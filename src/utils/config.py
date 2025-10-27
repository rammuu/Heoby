"""Helper utilities for loading and validating configuration files."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from omegaconf import DictConfig, OmegaConf


def load_yaml_config(path: str | Path) -> DictConfig:
    """Load a YAML config into an OmegaConf DictConfig."""
    cfg = OmegaConf.load(Path(path))
    if not isinstance(cfg, DictConfig):
        raise TypeError(f"Expected DictConfig, got {type(cfg)}")
    return cfg


def merge_configs(base: DictConfig, overrides: Dict[str, Any]) -> DictConfig:
    """Merge a dictionary of overrides into a DictConfig."""
    override_conf = OmegaConf.create(overrides)
    return OmegaConf.merge(base, override_conf)
