#!/bin/bash
# Smoke test script for the entire benchmark framework

set -e

echo "=== Multi-Agent Benchmark Smoke Tests ==="

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python -m venv .venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate || source .venv/Scripts/activate

# Install requirements
echo "Installing requirements..."
pip install -q -r requirements.txt

# Run pytest
echo "Running pytest..."
pytest -q

# Run adapter smoke tests
echo "Running adapter smoke tests..."
python scripts/run_adapters_smoke.py

echo "=== Smoke tests completed ==="

