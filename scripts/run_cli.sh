#!/bin/bash

# CLI script for running local LLM inference via Python adapter
# Usage: ./scripts/run_cli.sh "Your prompt here"

set -e

# Check if prompt is provided
if [ $# -eq 0 ]; then
    echo "Error: Please provide a prompt as an argument"
    echo "Usage: $0 \"Your prompt here\""
    exit 1
fi

PROMPT="$1"

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "Error: python3 is not available in PATH"
    exit 1
fi

# Check if run_inference.py exists
SCRIPT_PATH="./scripts/run_inference.py"
if [ ! -f "$SCRIPT_PATH" ]; then
    echo "Error: Python inference script not found at $SCRIPT_PATH"
    exit 1
fi

# Run inference via Python adapter
exec python3 "$SCRIPT_PATH" "$PROMPT"