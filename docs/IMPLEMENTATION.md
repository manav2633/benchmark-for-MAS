# Implementation Guide

This document explains how to use the benchmark framework, switch between MOCK and REAL modes, and run experiments safely.

## Quick Start

### Running Smoke Tests

```bash
# Run all smoke tests
bash scripts/run_all_smoke.sh

# Or run individually
pytest -q
python scripts/run_adapters_smoke.py
```

### Running a Single Workflow

```bash
# PO Approval
python workflows/po_approval/runner.py --fixture workflows/po_approval/fixtures/po_ok.json

# Loan Approval
python workflows/loan_approval/runner.py --fixture workflows/loan_approval/fixtures/loan_ok.json

# Onboarding
python workflows/onboarding/runner.py --fixture workflows/onboarding/fixtures/onboarding_ok.json

# Supply Chain Exception
python workflows/sc_exception/runner.py --fixture workflows/sc_exception/fixtures/sc_ok.json

# IT Incident
python workflows/it_incident/runner.py --fixture workflows/it_incident/fixtures/it_ok.json

# Contract Review
python workflows/contract_review/runner.py --fixture workflows/contract_review/fixtures/contract_ok.json
```

### Computing Metrics

```bash
python metrics/run_metrics.py
```

This will:
- Scan `results/` for all JSON result files
- Compute aggregated metrics
- Save to `results/aggregated_metrics.json` and `results/aggregated_metrics.csv`
- Print a summary table

### Running Full Experiments

```bash
# MOCK mode (default, safe)
python runner/experiment_runner.py \
    --frameworks langgraph,crewai \
    --llms mock \
    --scenarios po,onboarding \
    --repeats 3 \
    --mode MOCK

# Dry run (see what would be executed)
python runner/experiment_runner.py \
    --frameworks all \
    --llms mock \
    --scenarios all \
    --repeats 1 \
    --mode MOCK \
    --dry-run

# With cost cap
python runner/experiment_runner.py \
    --frameworks langgraph \
    --llms mock \
    --scenarios po \
    --repeats 10 \
    --mode MOCK \
    --cost-cap 1.0
```

### Generating Visualizations

```bash
# Open Jupyter notebook
jupyter notebook notebooks/experiment_master.ipynb

# Or execute programmatically
jupyter nbconvert --to notebook --execute notebooks/experiment_master.ipynb
```

This will generate:
- `results/figures/success_rate.png`
- `results/figures/duration_boxplot.png`
- `results/figures/messages_bar.png`
- `results/figures/adaptation_scatter.png`
- `results/latex_table_metrics.tex`

## Switching to REAL_MODE

### Step 1: Create configs/.env from Template

1. Copy the example environment file:
```bash
cp configs/.env.example configs/.env
```

2. Edit `configs/.env` and add your API keys:
```
OPENAI_API_KEY=sk-...          # Required for OpenAI-backed adapters
ANTHROPIC_API_KEY=sk-ant-...   # For Claude models
CREWAI_API_KEY=...             # For CrewAI framework
LANGGRAPH_TOKEN=...            # For LangGraph framework
```

3. **Important**: Never commit `configs/.env` to version control (it's in `.gitignore`).

### Step 2: Update Adapter Configuration

Edit `configs/adapters_config.json` to set `mock_mode: false` for adapters you want to use in real mode:

```json
{
  "langgraph": {
    "name": "langgraph",
    "mock_mode": false,
    "default_llm": "openai",
    "api_endpoint": "https://api.langgraph.com",
    "timeout": 30,
    "retry_policy": {
      "max_retries": 5,
      "base_delay": 1.0,
      "max_delay": 60.0
    },
    "cost_rates": {
      "openai_gpt-4": 0.00003,
      "openai_gpt-3.5-turbo": 0.000002,
      "default": 0.00002
    }
  }
}
```

### Step 3: Recommended Staged Approach

**Stage 1: Dry-Run (No API Calls)**
```bash
python runner/experiment_runner.py \
    --frameworks langgraph \
    --llms openai \
    --scenarios po \
    --repeats 1 \
    --mode REAL \
    --dry-run
```

This shows:
- Planned experiments
- Estimated cost per trial
- Total estimated cost

**Stage 2: Single Trial (Verify Setup)**
```bash
python runner/experiment_runner.py \
    --frameworks langgraph \
    --llms openai \
    --scenarios po \
    --repeats 1 \
    --mode REAL \
    --limit 1 \
    --cost-cap 2.00
```

**Stage 3: Small Batch (3 trials)**
```bash
python runner/experiment_runner.py \
    --frameworks langgraph \
    --llms openai \
    --scenarios po \
    --repeats 3 \
    --mode REAL \
    --cost-cap 5.00
```

**Stage 4: Scale Up (Full Matrix)**
```bash
python runner/experiment_runner.py \
    --frameworks langgraph,crewai \
    --llms openai,gemini \
    --scenarios po,loan,onboarding \
    --repeats 5 \
    --mode REAL \
    --cost-cap 50.00
```

### Step 4: Sample CLI Commands

**Dry-run (no real API calls):**
```bash
python runner/experiment_runner.py \
    --frameworks langgraph,crewai \
    --llms mock \
    --scenarios po,loan \
    --repeats 3 \
    --mode MOCK \
    --dry-run
```

**Small real smoke run (after configs/.env set):**
```bash
python runner/experiment_runner.py \
    --frameworks langgraph \
    --llms openai \
    --scenarios po \
    --repeats 1 \
    --mode REAL \
    --limit 1 \
    --cost-cap 2.00
```

**Full experiment with parallel execution:**
```bash
python runner/experiment_runner.py \
    --frameworks langgraph,crewai \
    --llms openai \
    --scenarios all \
    --repeats 3 \
    --mode REAL \
    --parallel \
    --max-workers 4 \
    --cost-cap 20.00 \
    --seed 42
```

### Cost-Safety Checklist

Before running REAL_MODE experiments:

- [ ] `configs/.env` created with valid API keys
- [ ] `configs/adapters_config.json` updated with `mock_mode: false`
- [ ] Dry-run executed and cost estimate reviewed
- [ ] `--cost-cap` set to reasonable limit
- [ ] `--repeats` set to small number initially (1-3)
- [ ] `--limit` used to restrict total experiments
- [ ] API rate limits understood for your provider
- [ ] Budget approved for estimated costs

### Example Cost-Cap Values

- **Testing/Development**: `--cost-cap 1.00` ($1)
- **Small Experiment**: `--cost-cap 10.00` ($10)
- **Medium Experiment**: `--cost-cap 50.00` ($50)
- **Large Experiment**: `--cost-cap 200.00` ($200)

### Debugging Common API Errors

**Authentication Errors (401/403):**
- Verify API keys in `configs/.env` are correct
- Check key hasn't expired or been revoked
- Ensure key has necessary permissions

**Rate Limit Errors (429):**
- Reduce `--max-workers` if using `--parallel`
- Increase retry delays in `adapters_config.json`
- Add delays between experiments manually

**Model Mismatch Errors:**
- Check `default_llm` in adapter config matches available models
- Verify model name format (e.g., "gpt-3.5-turbo" vs "gpt-3.5-turbo-16k")

**Network/Timeout Errors (5xx):**
- Check internet connectivity
- Increase `timeout` in adapter config
- Verify API endpoint URLs are correct

**Cost Cap Exceeded:**
- Review actual costs vs estimates
- Adjust `cost_rates` in adapter config if estimates are off
- Use `--force` to override (use with caution)

## Cost Control

### Estimating Costs

The framework estimates costs based on:
- Tokens = Messages × 30 (estimated tokens per message)
- Cost = Tokens × $0.000005 (example rate, adjust in `metrics/metrics.py`)

### Cost Control Strategies

1. **Use `--cost-cap`**: Abort if accumulated cost exceeds limit
   ```bash
   python runner/experiment_runner.py --cost-cap 10.0 ...
   ```

2. **Limit repeats**: Start small
   ```bash
   python runner/experiment_runner.py --repeats 1 ...
   ```

3. **Use `--limit`**: Limit total number of experiments
   ```bash
   python runner/experiment_runner.py --limit 5 ...
   ```

4. **Dry run first**: Always test with `--dry-run`
   ```bash
   python runner/experiment_runner.py --dry-run ...
   ```

5. **Monitor in real-time**: Check `results/` directory and cost estimates in logs

## Recommended Experiment Matrix

For a comprehensive benchmark:

```bash
# Phase 1: MOCK mode validation (safe, fast)
python runner/experiment_runner.py \
    --frameworks all \
    --llms mock \
    --scenarios all \
    --repeats 3 \
    --mode MOCK

# Phase 2: Single framework, single scenario (if using REAL mode)
python runner/experiment_runner.py \
    --frameworks langgraph \
    --llms openai \
    --scenarios po \
    --repeats 1 \
    --mode REAL \
    --cost-cap 1.0

# Phase 3: Full matrix (adjust based on budget)
python runner/experiment_runner.py \
    --frameworks langgraph,crewai \
    --llms openai,gemini \
    --scenarios po,loan,onboarding \
    --repeats 5 \
    --mode REAL \
    --cost-cap 50.0
```

## Workflow Structure

Each workflow follows this structure:

```
workflows/<workflow_name>/
  spec.md              # Workflow specification
  fixtures/            # Test fixtures (3 per workflow)
    <name>_ok.json     # Nominal case
    <name>_rejected.json  # Failure case
    <name>_escalated.json # Edge case
  oracle.py           # Expected outcomes
  workflow.py         # Workflow implementation
  runner.py          # CLI runner
  tests/             # Pytest tests
    test_<workflow>.py
  README.md          # Workflow documentation
```

## Adding New Workflows

1. Create workflow directory: `workflows/new_workflow/`
2. Add `spec.md`, `oracle.py`, `workflow.py`, `runner.py`
3. Create 3 fixtures in `fixtures/`
4. Add tests in `tests/`
5. Register in `runner/experiment_runner.py` `WORKFLOW_REGISTRY`
6. Update `README.md`

## Troubleshooting

### Tests Fail
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check that fixtures exist in workflow directories
- Verify Python version >= 3.10

### Adapter Errors in REAL Mode
- Verify `configs/.env` exists and contains required keys
- Check `configs/adapters_config.json` has correct settings
- Ensure network connectivity for API calls
- Review adapter-specific documentation

### Metrics Not Computing
- Verify results exist in `results/` directory
- Check JSON files are valid
- Ensure results follow standard schema (see `metrics/metrics.py`)

### Notebook Errors
- Install Jupyter: `pip install jupyter`
- Ensure results exist before running notebook
- Check that matplotlib backend is available

## File Structure

```
multiagent_benchmark/
  adapters/          # Framework adapters
  workflows/         # Six enterprise workflows
  metrics/          # Metrics computation
  runner/           # Experiment runner
  notebooks/        # Analysis notebooks
  configs/          # Configuration files
  results/          # Generated results (gitignored)
  tests/            # Test suite
  scripts/          # Utility scripts
  docs/             # Documentation
```

## How to Get More / Better Data

### Why You Might Want More Data

- **Improve statistical power**: More data = more reliable comparisons between frameworks
- **Cover more edge cases**: Diverse scenarios reveal framework strengths/weaknesses
- **Reduce variance**: Larger sample sizes increase confidence in claims
- **Domain diversity**: Test across different business contexts

### How to Get More Data

#### 1. Synthetic Data Generation

Write data generators for each workflow to cover parameter ranges:

```python
# Example: Generate PO approval fixtures with varying amounts
import json
import random

def generate_po_fixtures(n=100):
    for i in range(n):
        fixture = {
            "id": f"PO-GEN-{i:04d}",
            "amount": random.uniform(100, 50000),
            "vendor": f"Vendor-{random.choice(['A', 'B', 'C', 'D'])}",
            "department": random.choice(["IT", "HR", "Finance", "Operations"]),
            "budget_available": random.uniform(1000, 100000),
            "vendor_blacklisted": random.random() < 0.1,  # 10% blacklisted
            "manager_id": f"MGR-{random.randint(1, 10):03d}"
        }
        with open(f"workflows/po_approval/fixtures/auto_po_{i:04d}.json", "w") as f:
            json.dump(fixture, f, indent=2)
```

**Parameter Grids:**
- Use `itertools.product()` to generate all combinations
- Sample randomly from parameter distributions
- Add controlled noise for realism

#### 2. Public Datasets

For loan/finance/PO-like data:
- **Kaggle**: Search for "loan approval", "procurement", "purchase order"
- **UCI ML Repository**: Financial and business datasets
- **Government Open Data**: Procurement, contracts, approvals

**Sanitization Steps:**
1. Remove PII (names, addresses, SSNs)
2. Normalize fields to match workflow schema
3. Add required fields if missing
4. Validate data quality

#### 3. Company Logs (If Available)

If you have access to anonymized company data:
- **Ticket/Incident Logs**: For IT incident workflow
- **PO/Procurement Logs**: For PO approval workflow
- **HR Onboarding Records**: For onboarding workflow

**Privacy Requirements:**
- Anonymize all identifiers
- Aggregate sensitive fields
- Get approval from data governance team
- Follow GDPR/HIPAA regulations

#### 4. Crowdsourced Test Cases

Create templates and ask peers to create realistic cases:

```markdown
# Contract Review Test Case Template

- Contract Type: [service_agreement | nda | employment]
- Missing Fields: [list any missing required fields]
- Risky Clauses: [list any problematic clauses]
- Expected Outcome: [approved | needs_revision]
```

**Benefits:**
- Real-world scenarios from domain experts
- Diverse perspectives
- Edge cases you might miss

#### 5. Adversarial / Stress Cases

Deliberately craft tricky cases to test resilience:

- **Missing Fields**: Remove critical fields
- **Corrupted Data**: Invalid formats, wrong types
- **Repeated Failures**: Simulate retry scenarios
- **Boundary Conditions**: Max/min values, empty strings
- **Invalid Transitions**: States that shouldn't be reachable

#### 6. Parameter Sweep

For each workflow, run many parameter combinations:

```python
# Automated grid search
from itertools import product

amounts = [100, 1000, 10000, 50000]
vendors = ["Vendor-A", "Vendor-B", "Vendor-C"]
departments = ["IT", "HR", "Finance"]

for amount, vendor, dept in product(amounts, vendors, departments):
    # Generate and run fixture
    pass
```

### How to Integrate More Data

#### Add New Fixture Files

1. **Naming Convention:**
   - Auto-generated: `fixtures/auto_<workflow>_<id>.json`
   - Real data: `fixtures/real_<workflow>_<id>.json`
   - Adversarial: `fixtures/stress_<workflow>_<id>.json`

2. **Update Runner:**
   ```python
   # Support --fixture-dir to load many fixtures
   python runner/experiment_runner.py \
       --scenarios po \
       --fixture-dir workflows/po_approval/fixtures/auto_* \
       --repeats 1
   ```

3. **Expand Notebooks:**
   ```python
   # Filter by fixture source
   df[df['fixture_source'] == 'auto'].groupby('scenario').mean()
   df[df['fixture_source'] == 'real'].groupby('scenario').mean()
   ```

#### Best Practices

- **Version Control**: Tag fixture sets with versions
- **Metadata**: Add `fixture_source`, `generation_date`, `parameters` to each fixture
- **Validation**: Ensure all fixtures pass oracle checks
- **Documentation**: Document data sources and generation methods
- **Reproducibility**: Save random seeds used for generation

## Support

For issues or questions:
1. Check this documentation
2. Review workflow-specific READMEs
3. Examine test files for usage examples
4. Check `results/` for sample outputs
5. Review adapter logs in `results/<framework>/<llm>/<scenario>/` for API call details

