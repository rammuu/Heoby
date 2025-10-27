"""Logging configuration helpers."""

from __future__ import annotations

import logging
from typing import Optional

from rich.console import Console
from rich.logging import RichHandler


def configure_logging(level: str = "INFO", *, rich_tracebacks: bool = True) -> None:
    """Configure project-wide logging using rich for coloration."""
    console = Console()
    handler = RichHandler(
        console=console,
        show_path=False,
        rich_tracebacks=rich_tracebacks,
        tracebacks_show_locals=False,
    )
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(message)s",
        handlers=[handler],
    )


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """Retrieve a configured logger."""
    return logging.getLogger(name)
