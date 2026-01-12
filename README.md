# Hug LLM

[![Python Version](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub Issues](https://img.shields.io/github/issues/D9-cell/hug-llm)](https://github.com/D9-cell/hug-llm/issues)
[![GitHub Stars](https://img.shields.io/github/stars/D9-cell/hug-llm)](https://github.com/D9-cell/hug-llm/stargazers)

A production-ready local Large Language Model (LLM) inference system built with FastAPI, utilizing llama.cpp for efficient CPU-based inference and quantized Mistral models.

## Table of Contents

- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Workflow](#workflow)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

## Features

- **Local LLM Inference**: Run quantized Mistral models locally on CPU without external APIs
- **FastAPI Integration**: RESTful API for seamless integration with applications (planned for future release)
- **Efficient Quantization**: Q4_K_M quantization balancing quality and performance
- **Modular Architecture**: Clean separation of concerns with core utilities and services
- **Configuration Management**: Environment-based configuration for easy deployment
- **Structured Logging**: Comprehensive logging for monitoring and debugging
- **CLI Support**: Command-line interface for direct inference

## Prerequisites

Before setting up the project, ensure your system meets these requirements:

- **Operating System**: Linux (Ubuntu 20.04+ recommended)
- **Python**: 3.12 or higher
- **CPU**: x86_64 with AVX2 support (Intel Core i5/AMD Ryzen 5 or better)
- **RAM**: Minimum 8GB, recommended 16GB+
- **Storage**: ~5GB free space for model and dependencies
- **Internet**: Required for initial model download

### System Dependencies

Install required system packages:

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install -y build-essential cmake git wget curl

# For llama.cpp compilation
sudo apt install -y libcurl4-openssl-dev
```

### Python Environment

Install uv package manager (if not already installed):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Quick Start

For experienced users who have all prerequisites installed:

```bash
git clone https://github.com/D9-cell/hug-llm.git
cd hug-llm
uv sync
cd llama.cpp && mkdir build && cd build && cmake .. && make -j$(nproc) && cd ../..
mkdir models && wget -P models https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.1-GGUF/resolve/main/mistral-7b-instruct-v0.1.Q4_K_M.gguf
./scripts/run_cli.sh "Hello, world!"
```

## Installation

Follow these steps to set up the project on a fresh machine:

1. **Clone the repository**:

   ```bash
   git clone https://github.com/D9-cell/hug-llm.git
   cd hug-llm
   ```

2. **Set up Python environment**:

   ```bash
   # Create virtual environment and install dependencies
   uv sync
   ```

3. **Build llama.cpp**:

   ```bash
   cd llama.cpp
   mkdir -p build && cd build
   cmake .. -DCMAKE_BUILD_TYPE=Release
   make -j$(nproc)
   cd ../..
   ```

4. **Download the model**:

   ```bash
   # Create models directory if it doesn't exist
   mkdir -p models

   # Download Mistral model (this may take several minutes)
   wget -O models/mistral-7b-instruct-v0.1.Q4_K_M.gguf \
        https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.1-GGUF/resolve/main/mistral-7b-instruct-v0.1.Q4_K_M.gguf
   ```

5. **Verify installation**:

   ```bash
   # Test CLI inference
   ./scripts/run_cli.sh "Hello, world!"
   ```

## Configuration

The application uses environment variables for configuration. Create a `.env` file in the project root or export variables:

```bash
# Model configuration
export MODEL_PATH="models/mistral-7b-instruct-v0.1.Q4_K_M.gguf"
export CONTEXT_SIZE=2048
export MAX_TOKENS=512

# Inference parameters
export TEMPERATURE=0.7
export TOP_K=40
export TOP_P=0.9
export REPEAT_PENALTY=1.1

# System settings
export NUM_THREADS=4  # Adjust based on your CPU cores
export LOG_LEVEL="INFO"
```

Copy the example configuration:

```bash
cp .env.example .env  # If .env.example exists, otherwise create .env manually
```

## Usage

### CLI Inference

Run inference directly from the command line:

```bash
# Basic usage
./scripts/run_cli.sh "Explain quantum computing in simple terms"

# With custom prompt
./scripts/run_cli.sh "Write a Python function to calculate fibonacci numbers"
```

### API Usage (Future Release)

Once the FastAPI integration is complete, you can run the API server:

```bash
uv run uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Then make requests:

```bash
curl -X POST "http://localhost:8000/infer" \
     -H "Content-Type: application/json" \
     -d '{"prompt": "Write a haiku about AI"}'
```

## Project Structure

```
hug-llm/
├── app/                    # Main application package
│   ├── __init__.py
│   ├── core/              # Core utilities
│   │   ├── config.py      # Configuration management
│   │   └── logging.py     # Logging setup
│   ├── services/          # Business logic services
│   │   └── inference.py   # Inference adapter
│   └── api/               # API endpoints (future)
├── llama.cpp/             # llama.cpp inference engine
├── models/                # GGUF model files (downloaded)
├── scripts/               # Utility scripts
│   ├── run_cli.sh         # CLI entrypoint
│   └── run_inference.py   # Python inference runner
├── tests/                 # Test suite
│   ├── unit/              # Unit tests
│   ├── integration/       # Integration tests
│   └── performance/       # Performance tests
├── docs/                  # Documentation
├── main.py                # Application entry point
├── pyproject.toml         # Project configuration
├── uv.lock                # Dependency lock file
├── .env.example           # Environment configuration template
└── README.md              # This file
```

## Architecture & Data Flow

### System Architecture

The system follows a layered architecture separating concerns:

- **Presentation Layer**: CLI interface and future REST API
- **Application Layer**: Business logic, validation, and orchestration
- **Infrastructure Layer**: Model inference via llama.cpp subprocess
- **Data Layer**: Configuration management and logging

### Data Flow

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   User Input    │ -> │  CLI/API Handler │ -> │   Validation    │
│  (Text Prompt)  │    │                  │    │   & Config      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                         │
                                                         ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ Inference       │ <- │ Python Adapter   │ <- │ Subprocess Call │
│   Engine        │    │  (app/services)  │    │   to llama.cpp   │
│ (llama.cpp)     │    │                  │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                         │
                                                         ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Model File    │ -> │   GGUF Model     │ -> │ Token Generation│
│  (models/)      │    │   Loading        │    │   & Processing  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                         │
                                                         ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ Response        │ <- │   Output         │ <- │   Parsing &     │
│   Formatting    │    │   Processing     │    │   Cleaning      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

### Key Components

- **CLI Scripts** (`scripts/`): Entry points for command-line usage
- **Inference Service** (`app/services/inference.py`): Core logic interfacing with llama.cpp
- **Configuration** (`app/core/config.py`): Centralized settings management
- **Logging** (`app/core/logging.py`): Structured logging for observability

## Workflow

The system follows a modular workflow for LLM inference:

### High-Level Process

1. **Input Reception**: User provides a text prompt via CLI or API
2. **Validation**: Input is validated for safety and length constraints
3. **Configuration Loading**: System loads parameters from environment/config
4. **Inference Execution**: Python adapter prepares and executes llama.cpp subprocess
5. **Model Processing**: llama.cpp loads the GGUF model and generates tokens
6. **Response Formatting**: Output is parsed, cleaned, and formatted
7. **Logging**: All operations are logged for monitoring and debugging

### Detailed Flow

``` Data Flow
User Input
    ↓
Input Validation (length, safety)
    ↓
Configuration Loading (env vars, defaults)
    ↓
Inference Adapter (Python)
    ↓
Subprocess Call to llama.cpp
    ↓
Model Loading (GGUF file)
    ↓
Token Generation (with parameters)
    ↓
Output Parsing (extract text)
    ↓
Response Formatting
    ↓
User Output + Logging
```

### Key Components Interaction

- **CLI Script** (`run_cli.sh`): Entry point for command-line usage
- **Python Runner** (`run_inference.py`): Orchestrates inference with error handling
- **Inference Service** (`app/services/inference.py`): Core logic for llama.cpp integration
- **Configuration** (`app/core/config.py`): Manages all settings and parameters
- **Logging** (`app/core/logging.py`): Provides structured logging throughout

## Testing

Run the test suite to verify functionality:

```bash
# Run all tests
uv run pytest

# Run specific test categories
uv run pytest tests/unit/
uv run pytest tests/integration/
uv run pytest tests/performance/

# With verbose output
uv run pytest -v
```

## Troubleshooting

### Common Issues

**Model Download Fails**

```bash
# Check internet connection
ping huggingface.co

# Manual download with resume
wget -c -O models/mistral-7b-instruct-v0.1.Q4_K_M.gguf \
     https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.1-GGUF/resolve/main/mistral-7b-instruct-v0.1.Q4_K_M.gguf
```

**Build Errors in llama.cpp**

```bash
# Clean build
cd llama.cpp
rm -rf build
mkdir build && cd build

# Check CMake version
cmake --version

# Rebuild with verbose output
cmake .. -DCMAKE_VERBOSE_MAKEFILE=ON
make
```

**Performance Issues**

- Reduce `CONTEXT_SIZE` to 1024 for faster responses
- Increase `NUM_THREADS` to match your CPU cores
- Lower `TEMPERATURE` to 0.1 for more deterministic outputs

**Memory Errors**

- Ensure at least 8GB RAM is available
- Close other memory-intensive applications
- Try smaller context sizes

**Python Environment Issues**

```bash
# Recreate environment
rm -rf .venv
uv sync

# Check Python version
python --version
```

### Logs and Debugging

Check logs for detailed error information:

```bash
# View recent logs
tail -f logs/app.log

# Enable debug logging
export LOG_LEVEL=DEBUG
./scripts/run_cli.sh "Test prompt"
```

### Getting Help

If you encounter issues not covered here:

1. Check the [Issues](https://github.com/D9-cell/hug-llm/issues) page on GitHub
2. Review the documentation in `docs/`
3. Ensure all prerequisites are met

## Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes and add tests
4. Run tests: `uv run pytest`
5. Commit your changes: `git commit -am 'Add your feature'`
6. Push to the branch: `git push origin feature/your-feature`
7. Submit a pull request

See `docs/contributing.md` for detailed guidelines.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

Individual components:

- llama.cpp: MIT License
- Mistral models: Apache 2.0 License
