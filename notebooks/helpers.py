"""
Helper functions for notebooks.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, List, Optional


def safe_load_json(path: str) -> Optional[Dict[str, Any]]:
    """Safely load a JSON file, returning None if it doesn't exist or is invalid."""
    try:
        with open(path, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Warning: Could not load {path}: {e}")
        return None


def ensure_dir(path: str):
    """Ensure a directory exists, creating it if necessary."""
    Path(path).mkdir(parents=True, exist_ok=True)


def load_all_results(results_dir: str = "results") -> List[Dict[str, Any]]:
    """Load all result JSON files from a directory."""
    results = []
    results_path = Path(results_dir)
    
    if not results_path.exists():
        return results
    
    # Exclude aggregated files
    excluded_patterns = ["aggregated_metrics", "metrics_per_run", "adapters_test", "figures"]
    
    for json_file in results_path.rglob("*.json"):
        if any(pattern in str(json_file) for pattern in excluded_patterns):
            continue
        
        result = safe_load_json(str(json_file))
        if result:
            results.append(result)
    
    return results

