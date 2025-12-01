# Demo Commands - Show Project Works in MOCK Mode

## Quick Demo (One Command)

### Windows PowerShell:
```powershell
.\scripts\verify_mock_mode.ps1
```

### Linux/Mac:
```bash
bash scripts/verify_mock_mode.sh
```

This single command will:
1. ✅ Run all 6 workflows
2. ✅ Test both adapters (LangGraph & CrewAI)
3. ✅ Compute aggregated metrics
4. ✅ Run all 14 pytest tests

## Manual Demo (Step by Step)

### Step 1: Set Environment (Windows PowerShell)
```powershell
$env:PYTHONPATH = "."
```

### Step 2: Run All Workflows
```powershell
python workflows/po_approval/runner.py
python workflows/loan_approval/runner.py
python workflows/onboarding/runner.py
python workflows/sc_exception/runner.py
python workflows/it_incident/runner.py
python workflows/contract_review/runner.py
```

**Expected:** 6 success messages, 6 JSON files created in `results/`

### Step 3: Test Adapters
```powershell
python scripts/run_adapters_smoke.py
```

**Expected:** Both LangGraph and CrewAI adapters run successfully in mock mode

### Step 4: Compute Metrics
```powershell
python -c "import sys; sys.path.insert(0, '.'); from metrics.run_metrics import main; main()"
```

**Expected:** Metrics summary showing 100% success rate, cost estimates, etc.

### Step 5: Run Tests
```powershell
pytest tests/ -q
```

**Expected:** `14 passed in 0.XXs`

## What Gets Generated

After running the demo, you'll have:

### Results Files:
- `results/po_po_ok.json` - PO Approval result
- `results/loan_loan_ok.json` - Loan Approval result
- `results/onboarding_onboarding_ok.json` - Onboarding result
- `results/sc_sc_ok.json` - Supply Chain Exception result
- `results/it_it_ok.json` - IT Incident result
- `results/contract_contract_ok.json` - Contract Review result

### Adapter Test Results:
- `results/adapters_test/langgraph/langgraph_po_ok.json`
- `results/adapters_test/crewai/crewai_po_ok.json`

### Metrics:
- `results/aggregated_metrics.json` - Full metrics in JSON
- `results/aggregated_metrics.csv` - Metrics in CSV format
- `results/metrics_per_run.json` - Individual run metrics

## Verify Success

Check the metrics summary should show:
- ✅ **Success Rate: 100.00%**
- ✅ **Total Runs: 7+** (6 workflows + adapter tests)
- ✅ **All tests pass: 14 passed**

## Next: Run Full Experiment

To run a full experiment matrix:

```powershell
python runner/experiment_runner.py --frameworks langgraph,crewai --llms mock --scenarios po,loan,onboarding --repeats 3 --mode MOCK
```

This will create a full experiment matrix and save results to `results/<framework>/<llm>/<scenario>/`

## View Results

### Quick View (PowerShell):
```powershell
# View aggregated metrics
Get-Content results/aggregated_metrics.json | ConvertFrom-Json | ConvertTo-Json -Depth 10

# List all results
Get-ChildItem results/*.json | Select-Object Name
```

### View in Notebook:
```powershell
jupyter notebook notebooks/experiment_master.ipynb
```

Then run all cells to generate visualizations.

## Success Indicators

✅ All workflows complete without errors  
✅ Adapter tests pass  
✅ Metrics compute successfully  
✅ All 14 pytest tests pass  
✅ Results JSON files are valid  
✅ Success rate = 100% (expected in mock mode)  
✅ No external API calls made (mock mode)

## Troubleshooting

**If imports fail:**
```powershell
$env:PYTHONPATH = "."
```

**If tests fail:**
```powershell
pytest tests/ -v  # Run with verbose output
```

**If no results found:**
Make sure you ran Step 2 (workflows) before Step 4 (metrics)

