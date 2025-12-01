# Quick Start - Verify MOCK Mode

This guide shows you how to quickly verify the project works in MOCK mode.

## Option 1: Run Verification Script (Recommended)

### Windows (PowerShell):
```powershell
.\scripts\verify_mock_mode.ps1
```

### Linux/Mac (Bash):
```bash
bash scripts/verify_mock_mode.sh
```

## Option 2: Manual Step-by-Step

### Step 1: Run All 6 Workflows

```powershell
# Set PYTHONPATH (Windows PowerShell)
$env:PYTHONPATH = "."

# Run each workflow
python workflows/po_approval/runner.py
python workflows/loan_approval/runner.py
python workflows/onboarding/runner.py
python workflows/sc_exception/runner.py
python workflows/it_incident/runner.py
python workflows/contract_review/runner.py
```

**Expected Output:** Each workflow should print:
```
PO Approval workflow completed. Result saved to: results/po_po_ok.json
Status: approved
```

### Step 2: Run Adapter Smoke Tests

```powershell
python scripts/run_adapters_smoke.py
```

**Expected Output:**
```
Running adapter smoke tests...
Testing langgraph adapter...
  Status: approved
  Scenario: po
  Result saved to: results/adapters_test/langgraph/langgraph_po_ok.json
Testing crewai adapter...
  Status: approved
  Scenario: po
  Result saved to: results/adapters_test/crewai/crewai_po_ok.json
Adapter smoke tests completed.
```

### Step 3: Compute Metrics

```powershell
python -c "import sys; sys.path.insert(0, '.'); from metrics.run_metrics import main; main()"
```

**Expected Output:**
```
Scanning results directory...
Found X result files.
Loading results...
Loaded X valid results.
Computing aggregated metrics...
Saved per-run metrics to: results/metrics_per_run.json
Saved aggregated metrics (JSON) to: results/aggregated_metrics.json
Saved aggregated metrics (CSV) to: results/aggregated_metrics.csv

============================================================
METRICS SUMMARY
============================================================
Total Runs: X
Success Rate: 100.00%
  Successful: X
  Failed: 0
...
```

### Step 4: Run All Tests

```powershell
pytest -q
```

**Expected Output:**
```
..............                                                           [100%]
14 passed in 0.XXs
```

## Step 5: Verify Results

### Check Generated Files:

1. **Workflow Results:**
   ```powershell
   ls results/*.json
   ```
   Should show: `po_po_ok.json`, `loan_loan_ok.json`, `onboarding_onboarding_ok.json`, etc.

2. **Adapter Test Results:**
   ```powershell
   ls results/adapters_test/*/*.json
   ```
   Should show adapter test results for langgraph and crewai.

3. **Metrics:**
   ```powershell
   cat results/aggregated_metrics.json
   ```
   Should show aggregated metrics with success rate, latency, communication, etc.

## Step 6: Run Experiment Runner (Optional)

To run a full experiment matrix:

```powershell
python runner/experiment_runner.py --frameworks langgraph,crewai --llms mock --scenarios po,loan --repeats 2 --mode MOCK
```

**Expected Output:**
```
Experiment Matrix: 8 runs
  Frameworks: ['langgraph', 'crewai']
  LLMs: ['mock']
  Scenarios: ['po', 'loan']
  Repeats: 2
  Mode: MOCK

Running experiments...
Experiments: 100%|████████████| 8/8 [00:00<00:00, XX.XXit/s]

Completed 8 experiments
Total estimated cost: $0.XXXX
Results saved to: results/
```

## Step 7: Generate Visualizations (Optional)

If you have Jupyter installed:

```powershell
jupyter notebook notebooks/experiment_master.ipynb
```

Then run all cells to generate:
- `results/figures/success_rate.png`
- `results/figures/duration_boxplot.png`
- `results/figures/messages_bar.png`
- `results/figures/adaptation_scatter.png`
- `results/latex_table_metrics.tex`

## Success Criteria

✅ All 6 workflows run without errors  
✅ Adapter smoke tests pass  
✅ Metrics compute successfully  
✅ All 14 pytest tests pass  
✅ Results JSON files are generated  
✅ Aggregated metrics show 100% success rate (in mock mode)

## Troubleshooting

### Import Errors
If you see `ModuleNotFoundError`, make sure to set PYTHONPATH:
```powershell
$env:PYTHONPATH = "."
```

### No Results Found
If metrics show "0 results", make sure you ran the workflows first (Step 1).

### Test Failures
Run tests individually to see which one fails:
```powershell
pytest tests/test_smoke.py -v
pytest workflows/po_approval/tests/ -v
```

## Next Steps

Once MOCK mode is verified:
1. Review `docs/IMPLEMENTATION.md` for detailed usage
2. Try different workflow fixtures (see each workflow's `fixtures/` directory)
3. Experiment with the experiment runner
4. Switch to REAL mode (requires API keys - see `docs/IMPLEMENTATION.md`)

