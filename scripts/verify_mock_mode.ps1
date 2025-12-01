# PowerShell verification script to demonstrate project works in MOCK mode

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Multi-Agent Benchmark - MOCK Mode Verification" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Set PYTHONPATH
$env:PYTHONPATH = "."

Write-Host "Step 1: Running all 6 workflows..." -ForegroundColor Yellow
Write-Host "-----------------------------------" -ForegroundColor Yellow
python workflows/po_approval/runner.py
python workflows/loan_approval/runner.py
python workflows/onboarding/runner.py
python workflows/sc_exception/runner.py
python workflows/it_incident/runner.py
python workflows/contract_review/runner.py
Write-Host ""

Write-Host "Step 2: Running adapter smoke tests..." -ForegroundColor Yellow
Write-Host "-----------------------------------" -ForegroundColor Yellow
python scripts/run_adapters_smoke.py
Write-Host ""

Write-Host "Step 3: Computing metrics..." -ForegroundColor Yellow
Write-Host "-----------------------------------" -ForegroundColor Yellow
python -c "import sys; sys.path.insert(0, '.'); from metrics.run_metrics import main; main()"
Write-Host ""

Write-Host "Step 4: Running pytest tests..." -ForegroundColor Yellow
Write-Host "-----------------------------------" -ForegroundColor Yellow
pytest tests/ -q
Write-Host ""

Write-Host "==========================================" -ForegroundColor Green
Write-Host "Verification Complete!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Results are in: results/" -ForegroundColor Cyan
Write-Host "Metrics summary: results/aggregated_metrics.json" -ForegroundColor Cyan
Write-Host ""
Write-Host "To view results:" -ForegroundColor Yellow
Write-Host "  - Check results/*.json for workflow outputs"
Write-Host "  - Check results/adapters_test/ for adapter tests"
Write-Host "  - Check results/aggregated_metrics.json for metrics"

