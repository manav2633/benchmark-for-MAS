"""
Tests for metrics computation.
"""

import pytest
from metrics.metrics import (
    compute_success_rate,
    compute_latency_metrics,
    compute_communication_metrics,
    compute_plan_stability,
    compute_adaptation_and_resilience,
    compute_cost_metrics,
    compute_reproducibility,
    aggregate_all_metrics
)


def test_compute_success_rate():
    """Test success rate computation."""
    results = [
        {"status": "approved"},
        {"status": "completed"},
        {"status": "rejected"},
        {"status": "resolved"}
    ]
    
    metrics = compute_success_rate(results)
    assert metrics["total"] == 4
    assert metrics["successful"] == 3
    assert metrics["failed"] == 1
    assert metrics["success_rate"] == 0.75


def test_compute_latency_metrics():
    """Test latency metrics computation."""
    results = [
        {
            "metrics": {
                "total_duration": 1.0,
                "timeline": [{"duration": 0.5}, {"duration": 0.5}]
            }
        },
        {
            "metrics": {
                "total_duration": 2.0,
                "timeline": [{"duration": 1.0}, {"duration": 1.0}]
            }
        }
    ]
    
    metrics = compute_latency_metrics(results)
    assert metrics["avg_duration"] == 1.5
    assert metrics["median_duration"] == 1.5
    assert metrics["avg_step_latency"] == 0.75


def test_compute_communication_metrics():
    """Test communication metrics computation."""
    results = [
        {
            "metrics": {"messages_exchanged": 5},
            "agent_output": [{"a": 1}, {"b": 2}]
        },
        {
            "metrics": {"messages_exchanged": 3},
            "agent_output": [{"c": 3}]
        }
    ]
    
    metrics = compute_communication_metrics(results)
    assert metrics["total_messages"] == 8
    assert metrics["avg_messages"] == 4.0
    assert metrics["total_agent_responses"] == 3
    assert metrics["avg_agent_responses"] == 1.5


def test_compute_plan_stability():
    """Test plan stability computation."""
    results = [
        {"trace": ["a", "b", "c"]},
        {"trace": ["a", "b", "c"]},
        {"trace": ["a", "b"]}
    ]
    
    metrics = compute_plan_stability(results)
    assert "stability_score" in metrics
    assert metrics["stability_score"] >= 0.0
    assert metrics["stability_score"] <= 1.0


def test_compute_adaptation_and_resilience():
    """Test adaptation and resilience computation."""
    results = [
        {
            "metrics": {
                "adaptation_score": 0.8,
                "recovery_time": 10.0
            }
        },
        {
            "metrics": {
                "adaptation_score": 0.6,
                "recovery_time": 15.0
            }
        }
    ]
    
    metrics = compute_adaptation_and_resilience(results)
    assert metrics["avg_adaptation_score"] == 0.7
    assert metrics["avg_recovery_time"] == 12.5


def test_compute_cost_metrics():
    """Test cost metrics computation."""
    results = [
        {"metrics": {"messages_exchanged": 10}},
        {"metrics": {"messages_exchanged": 20}}
    ]
    
    metrics = compute_cost_metrics(results)
    assert metrics["total_tokens"] == 900  # (10 + 20) * 30
    assert metrics["total_cost"] > 0
    assert metrics["avg_cost_per_run"] > 0


def test_compute_reproducibility():
    """Test reproducibility computation."""
    results = [
        {"metrics": {"total_duration": 1.0, "messages_exchanged": 5}},
        {"metrics": {"total_duration": 1.0, "messages_exchanged": 5}},
        {"metrics": {"total_duration": 1.0, "messages_exchanged": 5}}
    ]
    
    metrics = compute_reproducibility(results)
    assert "reproducibility_score" in metrics
    assert metrics["reproducibility_score"] >= 0.0
    assert metrics["reproducibility_score"] <= 1.0


def test_aggregate_all_metrics():
    """Test aggregation of all metrics."""
    results = [
        {
            "status": "approved",
            "metrics": {
                "total_duration": 1.0,
                "messages_exchanged": 5,
                "timeline": [{"duration": 0.5}]
            },
            "trace": ["a", "b"],
            "agent_output": [{"x": 1}]
        }
    ]
    
    aggregated = aggregate_all_metrics(results)
    assert aggregated["run_count"] == 1
    assert "success_rate" in aggregated
    assert "latency" in aggregated
    assert "communication" in aggregated
    assert "plan_stability" in aggregated
    assert "adaptation_resilience" in aggregated
    assert "cost" in aggregated
    assert "reproducibility" in aggregated

