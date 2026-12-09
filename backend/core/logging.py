"""Centralized logging configuration for ResQFlow AI backend."""

import logging
import sys


def setup_logging(level: int = logging.INFO) -> logging.Logger:
    """Configure root logger with structured console formatting."""
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root = logging.getLogger("resqflow")
    if not root.handlers:
        root.addHandler(handler)
    root.setLevel(level)
    return root


logger = setup_logging()
