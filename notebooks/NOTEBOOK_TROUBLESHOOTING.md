# Notebook Troubleshooting Guide

## Issue: Notebook Shows "Loaded 0 results"

### Solution 1: Restart Kernel and Run All Cells

1. In Jupyter: **Kernel → Restart & Run All**
2. This ensures the working directory is set correctly

### Solution 2: Check Working Directory

The notebook automatically changes to the project root. If you see "Loaded 0 results", check:

1. **Cell 1 output** should show:
   ```
   Working directory: C:\Users\...\benchmark_2
   Project root: C:\Users\...\benchmark_2
   ```

2. If the working directory is wrong, manually run:
   ```python
   import os
   os.chdir('..')  # If you're in notebooks/ folder
   # or
   os.chdir('C:\\Users\\GUEST_USER\\Desktop\\benchmark_2')  # Absolute path
   ```

### Solution 3: Ensure Results Exist

Before running the notebook, make sure you have results:

```powershell
# Run this first
.\scripts\verify_mock_mode.ps1

# Or manually
$env:PYTHONPATH = "."
python workflows/po_approval/runner.py
python workflows/loan_approval/runner.py
# ... etc
```

Then check:
```powershell
ls results/*.json
```

You should see files like:
- `po_po_ok.json`
- `loan_loan_ok.json`
- `onboarding_onboarding_ok.json`
- etc.

### Solution 4: Manual Path Check

If still not working, add this cell at the beginning:

```python
import os
from pathlib import Path

# Check current directory
print(f"Current dir: {os.getcwd()}")

# Check if results directory exists
results_path = Path("results")
if results_path.exists():
    print(f"Results directory exists: {results_path.absolute()}")
    json_files = list(results_path.glob("*.json"))
    print(f"Found {len(json_files)} JSON files in results/")
    for f in json_files[:5]:  # Show first 5
        print(f"  - {f.name}")
else:
    print("❌ Results directory not found!")
    print(f"   Looking in: {results_path.absolute()}")
```

## Issue: Import Errors

### Fix: Set PYTHONPATH

If you get `ModuleNotFoundError`, the notebook should handle this automatically, but if not:

1. **In Jupyter**, add this as the first cell:
   ```python
   import sys
   import os
   from pathlib import Path
   
   # Get project root
   if os.getcwd().endswith('notebooks'):
       project_root = Path.cwd().parent
   else:
       project_root = Path.cwd()
   
   # Add to path
   if str(project_root) not in sys.path:
       sys.path.insert(0, str(project_root))
   
   # Change directory
   os.chdir(project_root)
   print(f"Project root: {project_root}")
   print(f"Python path includes: {project_root in [Path(p) for p in sys.path]}")
   ```

## Issue: Figures Not Generating

### Check:
1. Results are loaded (Cell 2 shows > 0 results)
2. DataFrame is created (Cell 4 shows shape)
3. `results/figures/` directory exists

### Manual Check:
```python
import os
print(f"Figures dir exists: {os.path.exists('results/figures')}")
```

If not, create it:
```python
from notebooks.helpers import ensure_dir
ensure_dir("results/figures")
```

## Issue: Empty DataFrame

If DataFrame is empty but results are loaded:

1. Check if results have the expected structure:
   ```python
   if results:
       print("First result keys:", list(results[0].keys()))
       print("Has 'scenario':", 'scenario' in results[0])
       print("Has 'metrics':", 'metrics' in results[0])
   ```

2. Results from workflow runners don't have `experiment` key - that's normal!
   The notebook handles this by using `r.get('scenario')` as fallback.

## Quick Test

Run this in a notebook cell to test everything:

```python
import sys
import os
from pathlib import Path

# Setup
project_root = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(project_root))
os.chdir(project_root)

# Test imports
from notebooks.helpers import load_all_results
from metrics.metrics import aggregate_all_metrics

# Test loading
results = load_all_results("results")
print(f"✅ Loaded {len(results)} results")

if results:
    print(f"✅ First result: {results[0].get('id')} - {results[0].get('scenario')}")
    aggregated = aggregate_all_metrics(results)
    print(f"✅ Metrics computed: {aggregated['run_count']} runs")
else:
    print("❌ No results! Run workflows first.")
```

## Expected Output

When working correctly, you should see:

**Cell 1:**
```
Working directory: C:\Users\...\benchmark_2
Project root: C:\Users\...\benchmark_2
```

**Cell 2:**
```
Loading results...
Loaded 7 results

Sample result:
  ID: PO-001
  Scenario: po
  Status: approved
  Metrics keys: ['start_time', 'end_time', 'total_duration', ...]
```

**Cell 3:**
```
Aggregated metrics computed
{
  "run_count": 7,
  "success_rate": {...},
  ...
}
```

**Cell 4:**
```
DataFrame created:
   framework  llm   scenario     status  duration  messages  adaptation_score
0       mock  mock         po   approved    0.000          2               0.0
...

Shape: (7, 7)

Scenarios: ['po' 'loan' 'onboarding' 'sc' 'it' 'contract']
Status counts:
approved      3
completed     1
resolved      2
```

## Still Not Working?

1. **Restart Jupyter kernel completely**
2. **Close and reopen the notebook**
3. **Check file paths** - make sure you're in the right directory
4. **Run workflows first** - ensure results exist before opening notebook

