"""
Logging configuration for the LLM inference system.

Provides structured logging with consistent formatting and levels.
Uses Python's built-in logging module for zero external dependencies.
"""

import logging
import sys
from typing import Optional

from .config import Config


class Logger:
    """Centralized logging configuration."""

    _logger: Optional[logging.Logger] = None

    @classmethod
    def get_logger(cls, name: str = "llm_inference") -> logging.Logger:
        """Get or create the application logger."""
        if cls._logger is None:
            cls._setup_logger()
        return logging.getLogger(name)

    @classmethod
    def _setup_logger(cls) -> None:
        """Configure the root logger with structured formatting."""
        # Create logger
        logger = logging.getLogger("llm_inference")
        logger.setLevel(getattr(logging, Config.LOG_LEVEL.upper(), logging.INFO))

        # Remove existing handlers to avoid duplicates
        logger.handlers.clear()

        # Create console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logger.level)

        # Create formatter
        formatter = logging.Formatter(
            fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        console_handler.setFormatter(formatter)

        # Add handler to logger
        logger.addHandler(console_handler)

        # Prevent propagation to root logger
        logger.propagate = False

        cls._logger = logger


# Global logger instance
logger = Logger.get_logger()