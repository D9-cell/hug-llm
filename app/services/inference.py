"""
Inference adapter service for llama.cpp integration.

This module provides a clean Python interface to llama.cpp inference engine.
It handles subprocess execution, safety limits, and output parsing while
ensuring all model operations remain in the C++ binary.
"""

import subprocess
import time
from typing import Optional

from ..core.config import Config
from ..core.logging import logger


class InferenceError(Exception):
    """Base exception for inference-related errors."""
    pass


class ModelNotFoundError(InferenceError):
    """Raised when the model file is not found."""
    pass


class BinaryNotFoundError(InferenceError):
    """Raised when the llama.cpp binary is not found."""
    pass


class InferenceTimeoutError(InferenceError):
    """Raised when inference exceeds the timeout limit."""
    pass


class InvalidPromptError(InferenceError):
    """Raised when the input prompt is invalid."""
    pass


def run_inference(prompt: str, timeout_seconds: Optional[float] = None) -> str:
    """
    Run inference using llama.cpp via subprocess.

    Args:
        prompt: The input prompt for generation
        timeout_seconds: Optional timeout override (uses config default if None)

    Returns:
        The generated text response (clean, without logs or prompts)

    Raises:
        Various InferenceError subclasses for different failure modes
    """
    # Input validation
    if not isinstance(prompt, str):
        raise InvalidPromptError("Prompt must be a string")

    if not prompt.strip():
        raise InvalidPromptError("Prompt cannot be empty")

    if len(prompt) > Config.DEFAULT_CONTEXT_SIZE:
        raise InvalidPromptError(
            f"Prompt too long: {len(prompt)} > {Config.DEFAULT_CONTEXT_SIZE}"
        )

    # Use configured timeout or default
    timeout = timeout_seconds or 300.0  # 5 minutes default

    logger.info(f"Starting inference for prompt (length: {len(prompt)})")

    # Build command arguments
    cmd = [
        Config.LLAMA_CPP_BINARY_PATH,
        "-m", Config.MODEL_PATH,
        "-p", prompt,
        "-c", str(Config.DEFAULT_CONTEXT_SIZE),
        "-t", str(Config.DEFAULT_THREADS),
        "-n", str(Config.DEFAULT_MAX_TOKENS),
        "--temp", str(Config.DEFAULT_TEMPERATURE),
        "--top-k", str(Config.DEFAULT_TOP_K),
        "--top-p", str(Config.DEFAULT_TOP_P),
        "--repeat-penalty", str(Config.DEFAULT_REPEAT_PENALTY),
        "--log-disable"  # Minimize log output for cleaner parsing
    ]

    logger.debug(f"Executing command: {' '.join(cmd)}")

    try:
        # Execute subprocess with safety limits
        start_time = time.time()
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False  # Don't raise on non-zero exit
        )
        execution_time = time.time() - start_time

        logger.info(f"Inference completed in {execution_time:.2f}s")

        # Check for execution errors
        if result.returncode != 0:
            error_msg = f"llama.cpp exited with code {result.returncode}"
            if result.stderr:
                error_msg += f": {result.stderr.strip()}"
            logger.error(error_msg)
            raise InferenceError(error_msg)

        # Parse the output
        response = _parse_llama_output(result.stdout, prompt)
        logger.info(f"Generated response (length: {len(response)})")

        return response

    except subprocess.TimeoutExpired:
        logger.error(f"Inference timed out after {timeout}s")
        raise InferenceTimeoutError(f"Inference timed out after {timeout} seconds")

    except FileNotFoundError as e:
        if "llama-cli" in str(e):
            raise BinaryNotFoundError(f"llama.cpp binary not found: {Config.LLAMA_CPP_BINARY_PATH}")
        else:
            raise InferenceError(f"File not found: {e}")

    except Exception as e:
        logger.error(f"Unexpected error during inference: {e}")
        raise InferenceError(f"Inference failed: {e}")


def _parse_llama_output(stdout: str, original_prompt: str) -> str:
    """
    Parse llama.cpp output to extract only the generated response.

    Args:
        stdout: Raw stdout from llama.cpp
        original_prompt: The original input prompt

    Returns:
        Clean generated text only
    """
    lines = stdout.strip().split('\n')

    # Find the start of the response (after the echoed prompt)
    response_start = -1
    for i, line in enumerate(lines):
        if line.strip() == f"> {original_prompt}":
            response_start = i + 1
            break

    if response_start == -1:
        logger.warning("Could not find prompt echo in output")
        # Fallback: look for any line starting with response
        for i, line in enumerate(lines):
            if not line.startswith('>') and not line.startswith('build') and line.strip():
                response_start = i
                break

    if response_start == -1:
        raise InferenceError("Could not parse response from llama.cpp output")

    # Find the end of the response (before stats)
    response_end = len(lines)
    for i in range(response_start, len(lines)):
        if lines[i].startswith('[') and 't/s' in lines[i]:
            response_end = i
            break

    # Extract response lines
    response_lines = lines[response_start:response_end]

    # Clean up the response
    response = '\n'.join(response_lines).strip()

    # Remove any remaining artifacts
    response = response.replace('<|im_end|>', '').strip()

    return response