"""
Configuration management for the LLM inference system.

This module centralizes all configuration settings used throughout the application,
providing environment variable support with sensible defaults for production use.
"""

import os
from pathlib import Path
from typing import Optional


class Config:
    """Application configuration with environment variable support."""

    # Model and binary paths
    MODEL_PATH: str = os.environ.get(
        "LLM_MODEL_PATH",
        str(Path(__file__).parent.parent.parent / "models" / "mistral-7b-instruct-v0.1.Q4_K_M.gguf")
    )

    LLAMA_CPP_BINARY_PATH: str = os.environ.get(
        "LLAMA_CPP_BINARY_PATH",
        str(Path(__file__).parent.parent.parent / "llama.cpp" / "build" / "bin" / "llama-cli")
    )

    # Inference parameters
    DEFAULT_CONTEXT_SIZE: int = int(os.environ.get("LLM_DEFAULT_CONTEXT_SIZE", "2048"))
    DEFAULT_THREADS: int = int(os.environ.get("LLM_DEFAULT_THREADS", "4"))
    DEFAULT_MAX_TOKENS: int = int(os.environ.get("LLM_DEFAULT_MAX_TOKENS", "512"))

    # Generation parameters
    DEFAULT_TEMPERATURE: float = float(os.environ.get("LLM_DEFAULT_TEMPERATURE", "0.7"))
    DEFAULT_TOP_K: int = int(os.environ.get("LLM_DEFAULT_TOP_K", "40"))
    DEFAULT_TOP_P: float = float(os.environ.get("LLM_DEFAULT_TOP_P", "0.9"))
    DEFAULT_REPEAT_PENALTY: float = float(os.environ.get("LLM_DEFAULT_REPEAT_PENALTY", "1.1"))

    # Application settings
    LOG_LEVEL: str = os.environ.get("LLM_LOG_LEVEL", "INFO")

    @classmethod
    def validate(cls) -> None:
        """Validate configuration values."""
        if not Path(cls.MODEL_PATH).exists():
            raise ValueError(f"Model path does not exist: {cls.MODEL_PATH}")

        if not Path(cls.LLAMA_CPP_BINARY_PATH).exists():
            raise ValueError(f"llama.cpp binary path does not exist: {cls.LLAMA_CPP_BINARY_PATH}")

        if cls.DEFAULT_CONTEXT_SIZE <= 0:
            raise ValueError("Context size must be positive")

        if cls.DEFAULT_THREADS <= 0:
            raise ValueError("Thread count must be positive")

        if cls.DEFAULT_MAX_TOKENS <= 0:
            raise ValueError("Max tokens must be positive")


# Validate configuration on import
Config.validate()