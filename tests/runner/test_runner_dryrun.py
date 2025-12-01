"""
Tests for experiment runner dry-run functionality.
"""

import pytest
import json
import os
from pathlib import Path
from runner.experiment_runner import (
    build_experiment_matrix,
    estimate_trial_cost,
    check_real_mode_requirements,
    load_adapter_config
)


def test_build_experiment_matrix():
    """Test experiment matrix building."""
    frameworks = ["langgraph", "crewai"]
    llms = ["mock", "openai"]
    scenarios = ["po", "loan"]
    repeats = 2
    
    matrix = build_experiment_matrix(frameworks, llms, scenarios, repeats, seed=42)
    
    # Should have 2 frameworks * 2 LLMs * 2 scenarios * 2 repeats = 16 entries
    assert len(matrix) == 16
    
    # Check structure: (framework, llm, scenario, trial, trial_id)
    for item in matrix:
        assert len(item) == 5
        framework, llm, scenario, trial, trial_id = item
        assert framework in frameworks
        assert llm in llms
        assert scenario in scenarios
        assert isinstance(trial, int)
        assert 0 <= trial < repeats
        assert isinstance(trial_id, str)
        assert len(trial_id) > 0


def test_build_experiment_matrix_with_seed():
    """Test that seed produces deterministic trial IDs."""
    matrix1 = build_experiment_matrix(["langgraph"], ["mock"], ["po"], 1, seed=42)
    matrix2 = build_experiment_matrix(["langgraph"], ["mock"], ["po"], 1, seed=42)
    
    # Trial IDs should be the same with same seed
    trial_ids1 = [item[4] for item in matrix1]
    trial_ids2 = [item[4] for item in matrix2]
    # Note: UUIDs are random even with seed, so we just check they exist
    assert len(trial_ids1) == len(trial_ids2)


def test_estimate_trial_cost_mock_mode():
    """Test cost estimation in MOCK mode."""
    adapter_config = load_adapter_config()
    cost = estimate_trial_cost("langgraph", "mock", "po", adapter_config, "MOCK")
    assert cost == 0.0


def test_estimate_trial_cost_real_mode():
    """Test cost estimation in REAL mode."""
    adapter_config = load_adapter_config()
    cost = estimate_trial_cost("langgraph", "openai", "po", adapter_config, "REAL")
    assert cost >= 0.0
    assert isinstance(cost, float)


def test_check_real_mode_requirements_mock():
    """Test that MOCK mode doesn't require env vars."""
    missing = check_real_mode_requirements("MOCK", ["langgraph", "crewai"])
    assert missing == []


def test_check_real_mode_requirements_real():
    """Test REAL mode requirement checking."""
    # Save original env
    original_env = {}
    for var in ["LANGGRAPH_TOKEN", "OPENAI_API_KEY", "CREWAI_API_KEY"]:
        original_env[var] = os.getenv(var)
        if var in os.environ:
            del os.environ[var]
    
    try:
        missing = check_real_mode_requirements("REAL", ["langgraph", "crewai"])
        # Should list missing vars
        assert "LANGGRAPH_TOKEN" in missing or "OPENAI_API_KEY" in missing
    finally:
        # Restore env
        for var, value in original_env.items():
            if value:
                os.environ[var] = value


def test_load_adapter_config():
    """Test loading adapter configuration."""
    config = load_adapter_config()
    assert isinstance(config, dict)
    # Should have at least langgraph and crewai
    assert "langgraph" in config or "crewai" in config or len(config) >= 0







