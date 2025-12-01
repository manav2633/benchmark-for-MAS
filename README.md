# Multi-Agent Benchmark Framework

A comprehensive benchmark framework for assessing multi-agent systems in enterprise workflows.

## Quick Start

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run smoke tests:
```bash
pytest -q
```

3. Run a single workflow:
```bash
python workflows/po_approval/runner.py
```

4. Run full experiment:
```bash
python runner/experiment_runner.py --frameworks langgraph,crewai --llms mock --scenarios po --repeats 1 --mode MOCK
```

5. Compute metrics:
```bash
python metrics/run_metrics.py
```

6. Generate visualizations:
```bash
jupyter notebook notebooks/experiment_master.ipynb
```

## Project Structure

- `workflows/` - Six enterprise workflow implementations
- `adapters/` - Framework adapters (LangGraph, CrewAI) with mock mode
- `metrics/` - Benchmark metrics computation
- `runner/` - Experiment runner for matrix execution
- `notebooks/` - Analysis and visualization notebooks
- `configs/` - Configuration files
- `results/` - Generated results and artifacts

## Modes

- **MOCK_MODE** (default): Deterministic mock agents, no external APIs
- **REAL_MODE**: Requires `configs/.env` with API keys

See `docs/IMPLEMENTATION.md` for detailed usage.

