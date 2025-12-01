#!/bin/bash
# Verification script to demonstrate project works in MOCK mode

echo "=========================================="
echo "Multi-Agent Benchmark - MOCK Mode Verification"
echo "=========================================="
echo ""

# Set PYTHONPATH for Windows compatibility
export PYTHONPATH="."

echo "Step 1: Running all 6 workflows..."
echo "-----------------------------------"
python workflows/po_approval/runner.py
python workflows/loan_approval/runner.py
python workflows/onboarding/runner.py
python workflows/sc_exception/runner.py
python workflows/it_incident/runner.py
python workflows/contract_review/runner.py
echo ""

echo "Step 2: Running adapter smoke tests..."
echo "-----------------------------------"
python scripts/run_adapters_smoke.py
echo ""

echo "Step 3: Computing metrics..."
echo "-----------------------------------"
python -c "import sys; sys.path.insert(0, '.'); from metrics.run_metrics import main; main()"
echo ""

echo "Step 4: Running pytest tests..."
echo "-----------------------------------"
pytest tests/ -q
echo ""

echo "=========================================="
echo "Verification Complete!"
echo "=========================================="
echo ""
echo "Results are in: results/"
echo "Metrics summary: results/aggregated_metrics.json"
echo ""
echo "To view results:"
echo "  - Check results/*.json for workflow outputs"
echo "  - Check results/adapters_test/ for adapter tests"
echo "  - Check results/aggregated_metrics.json for metrics"

