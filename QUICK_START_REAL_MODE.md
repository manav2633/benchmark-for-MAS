# Quick Start: Running in REAL_MODE

## Step 1: Verify Your .env File

First, make sure your `configs/.env` file is set up correctly:

```powershell
# Test that environment variables are loaded
python -c "from dotenv import load_dotenv; import os; load_dotenv('configs/.env'); print('OPENAI_API_KEY:', 'SET ✓' if os.getenv('OPENAI_API_KEY') else 'NOT SET ✗')"
```

You should see: `OPENAI_API_KEY: SET ✓`

## Step 2: Update Adapter Configuration

Edit `configs/adapters_config.json` to enable REAL_MODE for the adapters you want to use:

```json
{
  "langgraph": {
    "name": "langgraph",
    "mock_mode": false,    // ← Change this to false
    "default_llm": "openai",
    ...
  },
  "crewai": {
    "name": "crewai",
    "mock_mode": false,    // ← Change this to false
    "default_llm": "openai",
    ...
  }
}
```

**Or keep mock_mode: true** and the CLI `--mode REAL` will override it.

## Step 3: Run Your First Experiment

### Option A: Dry-Run First (Recommended)

Always start with a dry-run to see what will happen:

```powershell
$env:PYTHONPATH = "."
python runner/experiment_runner.py `
    --frameworks langgraph `
    --llms openai `
    --scenarios po `
    --repeats 1 `
    --mode REAL `
    --dry-run
```

This will show you:
- What experiments will run
- Estimated cost per trial
- Total estimated cost
- **No actual API calls are made**

### Option B: Single Trial Test

After dry-run looks good, run one actual trial:

```powershell
$env:PYTHONPATH = "."
python runner/experiment_runner.py `
    --frameworks langgraph `
    --llms openai `
    --scenarios po `
    --repeats 1 `
    --mode REAL `
    --limit 1 `
    --cost-cap 2.00
```

**What this does:**
- Runs 1 experiment (PO approval with LangGraph + OpenAI)
- Sets cost cap at $2.00 (will abort if exceeded)
- Saves result to `results/langgraph/openai/po/<trial_id>.json`
- Shows actual cost and token usage

### Option C: Small Batch

Once single trial works, try a small batch:

```powershell
$env:PYTHONPATH = "."
python runner/experiment_runner.py `
    --frameworks langgraph `
    --llms openai `
    --scenarios po,loan `
    --repeats 2 `
    --mode REAL `
    --cost-cap 5.00
```

## Step 4: Check Results

After running, check your results:

```powershell
# List generated result files
Get-ChildItem -Recurse results\langgraph\*.json | Select-Object FullName

# View a result file
Get-Content results\langgraph\openai\po\*.json | ConvertFrom-Json | ConvertTo-Json -Depth 10
```

## Common Commands

### Test Both Adapters
```powershell
$env:PYTHONPATH = "."
python runner/experiment_runner.py `
    --frameworks langgraph,crewai `
    --llms openai `
    --scenarios po `
    --repeats 1 `
    --mode REAL `
    --cost-cap 5.00
```

### Run All Scenarios
```powershell
$env:PYTHONPATH = "."
python runner/experiment_runner.py `
    --frameworks langgraph `
    --llms openai `
    --scenarios all `
    --repeats 1 `
    --mode REAL `
    --cost-cap 10.00
```

### Parallel Execution (Faster)
```powershell
$env:PYTHONPATH = "."
python runner/experiment_runner.py `
    --frameworks langgraph `
    --llms openai `
    --scenarios po,loan `
    --repeats 3 `
    --mode REAL `
    --parallel `
    --max-workers 4 `
    --cost-cap 20.00
```

### With Reproducible Seed
```powershell
$env:PYTHONPATH = "."
python runner/experiment_runner.py `
    --frameworks langgraph `
    --llms openai `
    --scenarios po `
    --repeats 5 `
    --mode REAL `
    --seed 42 `
    --cost-cap 10.00
```

## What to Expect

### During Execution

You'll see:
```
======================================================================
EXPERIMENT RUNNER
======================================================================
Experiment Matrix: 1 runs
  Frameworks: ['langgraph']
  LLMs: ['openai']
  Scenarios: ['po']
  Repeats: 1
  Mode: REAL
  Estimated Total Cost: $0.0160
  Cost Cap: $2.00
======================================================================

⚠️  WARNING: REAL_MODE will make actual API calls and incur costs!
   Estimated cost: $0.0160
   Cost cap: $2.00
   Continue? (yes/no): yes

🚀 Running experiments...
Experiments: 100%|████████████| 1/1 [00:05<00:00,  5.23s/it]

======================================================================
EXPERIMENT SUMMARY
======================================================================
✅ Completed: 1 experiments
❌ Errors: 0
💰 Total Cost: $0.0156
⏱️  Elapsed Time: 5.23s
📁 Results saved to: results/
======================================================================
```

### Result File Structure

Results are saved to:
```
results/
  langgraph/
    openai/
      po/
        <trial_id>.json
```

Each result JSON includes:
- Workflow result (status, trace, actions)
- Metrics (duration, messages, tokens, cost)
- API call logs (with token usage)
- Experiment metadata

## Troubleshooting

### "REAL_MODE requires environment variables"
- Check that `configs/.env` exists
- Verify keys are set (no quotes, no spaces around `=`)
- Test with: `python -c "from dotenv import load_dotenv; import os; load_dotenv('configs/.env'); print(os.getenv('OPENAI_API_KEY'))"`

### "Invalid API Key"
- Verify key is correct (copy-paste from provider)
- Check key hasn't expired
- Ensure key has necessary permissions

### "Cost cap exceeded"
- Increase `--cost-cap` value
- Or use `--force` to override (use with caution)
- Check actual costs vs estimates

### "ModuleNotFoundError: No module named 'openai'"
```powershell
pip install openai
```

## Safety Tips

1. **Always start with `--dry-run`** to see estimated costs
2. **Use `--cost-cap`** to prevent unexpected charges
3. **Start small** (`--repeats 1`, `--limit 1`)
4. **Monitor your API usage** in provider dashboard
5. **Check results** after each run to verify everything works

## Next Steps

After successful runs:
1. Compute metrics: `python metrics/run_metrics.py`
2. Generate visualizations: Open `notebooks/experiment_master.ipynb`
3. Scale up gradually: Increase repeats and scenarios
4. Compare frameworks: Run same scenarios with different adapters

