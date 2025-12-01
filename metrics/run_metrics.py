"""
Script to run metrics computation on all results.
"""

import json
import os
from pathlib import Path
from typing import List, Dict, Any
from metrics.metrics import (
    load_result,
    aggregate_all_metrics,
    save_metrics_json,
    save_metrics_csv
)


def scan_results_directory(results_dir: str = "results") -> List[str]:
    """Scan results directory for JSON files, excluding aggregated files."""
    results = []
    results_path = Path(results_dir)
    
    if not results_path.exists():
        return results
    
    # Exclude aggregated files and adapter test files
    excluded_patterns = ["aggregated_metrics", "metrics_per_run", "adapters_test"]
    
    for json_file in results_path.rglob("*.json"):
        # Skip excluded patterns
        if any(pattern in str(json_file) for pattern in excluded_patterns):
            continue
        
        results.append(str(json_file))
    
    return results


def main():
    """Main function to compute and save metrics."""
    print("Scanning results directory...")
    result_files = scan_results_directory()
    
    if not result_files:
        print("No result files found in results/ directory.")
        return
    
    print(f"Found {len(result_files)} result files.")
    print("Loading results...")
    
    results_list = []
    for file_path in result_files:
        try:
            result = load_result(file_path)
            results_list.append(result)
        except Exception as e:
            print(f"Warning: Failed to load {file_path}: {e}")
            continue
    
    if not results_list:
        print("No valid results loaded.")
        return
    
    print(f"Loaded {len(results_list)} valid results.")
    print("Computing aggregated metrics...")
    
    aggregated = aggregate_all_metrics(results_list)
    
    # Save metrics
    os.makedirs("results", exist_ok=True)
    
    # Save per-run metrics (individual results)
    metrics_per_run_path = "results/metrics_per_run.json"
    with open(metrics_per_run_path, "w") as f:
        json.dump(results_list, f, indent=2)
    print(f"Saved per-run metrics to: {metrics_per_run_path}")
    
    # Save aggregated metrics
    aggregated_json_path = "results/aggregated_metrics.json"
    save_metrics_json(aggregated, aggregated_json_path)
    print(f"Saved aggregated metrics (JSON) to: {aggregated_json_path}")
    
    aggregated_csv_path = "results/aggregated_metrics.csv"
    save_metrics_csv(aggregated, aggregated_csv_path)
    print(f"Saved aggregated metrics (CSV) to: {aggregated_csv_path}")
    
    # Print summary table
    print("\n" + "="*60)
    print("METRICS SUMMARY")
    print("="*60)
    print(f"Total Runs: {aggregated['run_count']}")
    print(f"Success Rate: {aggregated['success_rate']['success_rate']:.2%}")
    print(f"  Successful: {aggregated['success_rate']['successful']}")
    print(f"  Failed: {aggregated['success_rate']['failed']}")
    print(f"\nLatency Metrics:")
    print(f"  Avg Duration: {aggregated['latency']['avg_duration']:.3f}s")
    print(f"  Median Duration: {aggregated['latency']['median_duration']:.3f}s")
    print(f"  P95 Duration: {aggregated['latency']['p95_duration']:.3f}s")
    print(f"  Avg Step Latency: {aggregated['latency']['avg_step_latency']:.3f}s")
    print(f"\nCommunication Metrics:")
    print(f"  Total Messages: {aggregated['communication']['total_messages']}")
    print(f"  Avg Messages: {aggregated['communication']['avg_messages']:.2f}")
    print(f"\nOther Metrics:")
    print(f"  Stability Score: {aggregated['plan_stability']['stability_score']:.3f}")
    print(f"  Adaptation Score: {aggregated['adaptation_resilience']['avg_adaptation_score']:.3f}")
    print(f"  Reproducibility Score: {aggregated['reproducibility']['reproducibility_score']:.3f}")
    print(f"  Total Cost: ${aggregated['cost']['total_cost']:.4f}")
    print(f"  Avg Cost per Run: ${aggregated['cost']['avg_cost_per_run']:.4f}")
    print("="*60)


if __name__ == "__main__":
    main()

