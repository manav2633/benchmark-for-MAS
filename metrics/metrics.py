"""
Core metrics computation functions.
"""

import json
import statistics
from typing import Dict, Any, List, Optional
from pathlib import Path


def load_result(path: str) -> Dict[str, Any]:
    """Load and normalize a result JSON file."""
    with open(path, "r") as f:
        result = json.load(f)
    
    # Normalize to standard schema
    normalized = {
        "id": result.get("id", "unknown"),
        "scenario": result.get("scenario", "unknown"),
        "status": result.get("status", "unknown"),
        "trace": result.get("trace", []),
        "actions": result.get("actions", []),
        "agent_output": result.get("agent_output", []),
        "logs": result.get("logs", []),
        "metrics": result.get("metrics", {})
    }
    
    return normalized


def compute_success_rate(results_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Compute success rate metrics."""
    if not results_list:
        return {"success_rate": 0.0, "total": 0, "successful": 0, "failed": 0}
    
    successful_statuses = ["approved", "completed", "resolved"]
    successful = sum(1 for r in results_list if r.get("status") in successful_statuses)
    total = len(results_list)
    
    return {
        "success_rate": successful / total if total > 0 else 0.0,
        "total": total,
        "successful": successful,
        "failed": total - successful
    }


def compute_latency_metrics(results_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Compute latency metrics (avg, median, p95, avg_step_latency)."""
    if not results_list:
        return {
            "avg_duration": 0.0,
            "median_duration": 0.0,
            "p95_duration": 0.0,
            "avg_step_latency": 0.0
        }
    
    durations = []
    step_durations = []
    
    for result in results_list:
        metrics = result.get("metrics", {})
        duration = metrics.get("total_duration", 0.0)
        if duration > 0:
            durations.append(duration)
        
        timeline = metrics.get("timeline", [])
        for step in timeline:
            step_dur = step.get("duration", 0.0)
            if step_dur > 0:
                step_durations.append(step_dur)
    
    durations_sorted = sorted(durations) if durations else [0.0]
    p95_idx = int(len(durations_sorted) * 0.95)
    p95_duration = durations_sorted[p95_idx] if p95_idx < len(durations_sorted) else durations_sorted[-1] if durations_sorted else 0.0
    
    return {
        "avg_duration": statistics.mean(durations) if durations else 0.0,
        "median_duration": statistics.median(durations) if durations else 0.0,
        "p95_duration": p95_duration,
        "avg_step_latency": statistics.mean(step_durations) if step_durations else 0.0
    }


def compute_communication_metrics(results_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Compute communication metrics (total/avg messages, agent_responses)."""
    if not results_list:
        return {
            "total_messages": 0,
            "avg_messages": 0.0,
            "total_agent_responses": 0,
            "avg_agent_responses": 0.0
        }
    
    total_messages = 0
    total_agent_responses = 0
    
    for result in results_list:
        metrics = result.get("metrics", {})
        messages = metrics.get("messages_exchanged", 0)
        total_messages += messages
        
        agent_outputs = result.get("agent_output", [])
        total_agent_responses += len(agent_outputs)
    
    return {
        "total_messages": total_messages,
        "avg_messages": total_messages / len(results_list) if results_list else 0.0,
        "total_agent_responses": total_agent_responses,
        "avg_agent_responses": total_agent_responses / len(results_list) if results_list else 0.0
    }


def compute_plan_stability(results_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Compute plan stability (variance on trace lengths -> stability score)."""
    if not results_list:
        return {"stability_score": 0.0, "trace_length_variance": 0.0}
    
    trace_lengths = [len(r.get("trace", [])) for r in results_list]
    
    if len(trace_lengths) < 2:
        return {"stability_score": 1.0, "trace_length_variance": 0.0}
    
    variance = statistics.variance(trace_lengths) if len(trace_lengths) > 1 else 0.0
    # Stability score: inverse of normalized variance (higher variance = lower stability)
    max_variance = max(trace_lengths) if trace_lengths else 1.0
    stability_score = 1.0 - min(variance / max_variance, 1.0) if max_variance > 0 else 1.0
    
    return {
        "stability_score": stability_score,
        "trace_length_variance": variance,
        "avg_trace_length": statistics.mean(trace_lengths)
    }


def compute_adaptation_and_resilience(results_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Compute adaptation and resilience metrics."""
    if not results_list:
        return {
            "avg_adaptation_score": 0.0,
            "avg_recovery_time": 0.0,
            "resilience_rate": 0.0
        }
    
    adaptation_scores = []
    recovery_times = []
    resilient_count = 0
    
    for result in results_list:
        metrics = result.get("metrics", {})
        adaptation_score = metrics.get("adaptation_score")
        if adaptation_score is not None:
            adaptation_scores.append(adaptation_score)
            if adaptation_score > 0.5:
                resilient_count += 1
        
        recovery_time = metrics.get("recovery_time")
        if recovery_time is not None:
            recovery_times.append(recovery_time)
    
    return {
        "avg_adaptation_score": statistics.mean(adaptation_scores) if adaptation_scores else 0.0,
        "avg_recovery_time": statistics.mean(recovery_times) if recovery_times else 0.0,
        "resilience_rate": resilient_count / len(results_list) if results_list else 0.0
    }


def compute_cost_metrics(results_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Compute cost metrics from token_usage or estimate."""
    if not results_list:
        return {
            "total_tokens": 0,
            "total_cost": 0.0,
            "avg_cost_per_run": 0.0,
            "cost_per_run": []
        }
    
    total_tokens = 0
    total_cost = 0.0
    cost_per_run = []
    
    for result in results_list:
        metrics = result.get("metrics", {})
        
        # Try to get actual token usage
        token_usage = metrics.get("token_usage", {})
        if "total_tokens" in token_usage:
            tokens = token_usage["total_tokens"]
            cost = token_usage.get("total_cost", 0.0)
        else:
            # Fallback: estimate from messages
            messages = metrics.get("messages_exchanged", 0)
            tokens = messages * 30  # Estimate: 30 tokens per message
            cost = tokens * 0.000005  # $0.000005 per token
        
        total_tokens += tokens
        total_cost += cost
        cost_per_run.append(cost)
    
    return {
        "total_tokens": total_tokens,
        "total_cost": total_cost,
        "avg_cost_per_run": total_cost / len(results_list) if results_list else 0.0,
        "cost_per_run": cost_per_run,
        "min_cost": min(cost_per_run) if cost_per_run else 0.0,
        "max_cost": max(cost_per_run) if cost_per_run else 0.0
    }


def compute_reproducibility(results_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Compute reproducibility metrics (variance of durations/messages)."""
    if not results_list:
        return {
            "duration_variance": 0.0,
            "message_variance": 0.0,
            "reproducibility_score": 0.0
        }
    
    durations = []
    messages = []
    
    for result in results_list:
        metrics = result.get("metrics", {})
        duration = metrics.get("total_duration", 0.0)
        message_count = metrics.get("messages_exchanged", 0)
        durations.append(duration)
        messages.append(message_count)
    
    duration_variance = statistics.variance(durations) if len(durations) > 1 else 0.0
    message_variance = statistics.variance(messages) if len(messages) > 1 else 0.0
    
    # Reproducibility score: inverse of normalized variance
    avg_duration = statistics.mean(durations) if durations else 1.0
    avg_messages = statistics.mean(messages) if messages else 1.0
    
    duration_norm_var = duration_variance / (avg_duration ** 2) if avg_duration > 0 else 0.0
    message_norm_var = message_variance / (avg_messages ** 2) if avg_messages > 0 else 0.0
    
    reproducibility_score = 1.0 - min((duration_norm_var + message_norm_var) / 2.0, 1.0)
    
    return {
        "duration_variance": duration_variance,
        "message_variance": message_variance,
        "reproducibility_score": reproducibility_score
    }


def aggregate_all_metrics(results_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Aggregate all metrics into a single dictionary."""
    aggregated = {
        "run_count": len(results_list),
        "success_rate": compute_success_rate(results_list),
        "latency": compute_latency_metrics(results_list),
        "communication": compute_communication_metrics(results_list),
        "plan_stability": compute_plan_stability(results_list),
        "adaptation_resilience": compute_adaptation_and_resilience(results_list),
        "cost": compute_cost_metrics(results_list),
        "reproducibility": compute_reproducibility(results_list)
    }
    
    # Add token usage summary if available
    token_usage_list = []
    for result in results_list:
        token_usage = result.get("metrics", {}).get("token_usage", {})
        if token_usage:
            token_usage_list.append(token_usage)
    
    if token_usage_list:
        total_tokens = sum(t.get("total_tokens", 0) for t in token_usage_list)
        total_cost = sum(t.get("total_cost", 0) for t in token_usage_list)
        aggregated["token_usage"] = {
            "total_tokens": total_tokens,
            "total_cost": total_cost,
            "avg_tokens_per_run": total_tokens / len(token_usage_list) if token_usage_list else 0,
            "runs_with_tokens": len(token_usage_list)
        }
    
    return aggregated


def save_metrics_json(aggregated: Dict[str, Any], path: str):
    """Save aggregated metrics to JSON file."""
    with open(path, "w") as f:
        json.dump(aggregated, f, indent=2)


def save_metrics_csv(aggregated: Dict[str, Any], path: str):
    """Save aggregated metrics to CSV file."""
    import csv
    
    # Flatten the nested structure for CSV
    rows = []
    
    # Extract top-level metrics
    row = {
        "run_count": aggregated.get("run_count", 0),
        "success_rate": aggregated.get("success_rate", {}).get("success_rate", 0.0),
        "successful": aggregated.get("success_rate", {}).get("successful", 0),
        "failed": aggregated.get("success_rate", {}).get("failed", 0),
        "avg_duration": aggregated.get("latency", {}).get("avg_duration", 0.0),
        "median_duration": aggregated.get("latency", {}).get("median_duration", 0.0),
        "p95_duration": aggregated.get("latency", {}).get("p95_duration", 0.0),
        "avg_step_latency": aggregated.get("latency", {}).get("avg_step_latency", 0.0),
        "total_messages": aggregated.get("communication", {}).get("total_messages", 0),
        "avg_messages": aggregated.get("communication", {}).get("avg_messages", 0.0),
        "stability_score": aggregated.get("plan_stability", {}).get("stability_score", 0.0),
        "avg_adaptation_score": aggregated.get("adaptation_resilience", {}).get("avg_adaptation_score", 0.0),
        "avg_recovery_time": aggregated.get("adaptation_resilience", {}).get("avg_recovery_time", 0.0),
        "total_cost": aggregated.get("cost", {}).get("total_cost", 0.0),
        "avg_cost_per_run": aggregated.get("cost", {}).get("avg_cost_per_run", 0.0),
        "reproducibility_score": aggregated.get("reproducibility", {}).get("reproducibility_score", 0.0)
    }
    
    rows.append(row)
    
    with open(path, "w", newline="") as f:
        if rows:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)

