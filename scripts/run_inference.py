#!/usr/bin/env python3
"""
Python entrypoint for inference execution.

This script provides a clean interface for running inference through the
Python adapter service, maintaining the same behavior as the original CLI.
"""

import sys
import os

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from app.services.inference import run_inference
from app.core.logging import logger


def main():
    """Main entrypoint for inference execution."""
    if len(sys.argv) != 2:
        print("Usage: python run_inference.py \"Your prompt here\"", file=sys.stderr)
        sys.exit(1)

    prompt = sys.argv[1]

    try:
        print(f"Running inference with prompt: {prompt}")
        print("Model:", os.path.basename(os.environ.get("LLM_MODEL_PATH", "mistral-7b-instruct-v0.1.Q4_K_M.gguf")))
        print("Context size:", os.environ.get("LLM_DEFAULT_CONTEXT_SIZE", "2048"))
        print("Threads:", os.environ.get("LLM_DEFAULT_THREADS", "4"))
        print("Max tokens:", os.environ.get("LLM_DEFAULT_MAX_TOKENS", "512"))
        print("---")

        response = run_inference(prompt)
        print(response)

    except Exception as e:
        logger.error(f"Inference failed: {e}")
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()