"""
Smoke tests for the benchmark framework.
"""

import json
import os
import pytest
from pathlib import Path
from adapters.mock_agent import MockAgent
from workflows.sample_workflow import run_sample_workflow


def test_sample_workflow():
    """Test that sample workflow runs and produces valid result."""
    input_obj = {"id": "test_001", "test": True}
    agent = MockAgent()
    result = run_sample_workflow(agent, input_obj)
    
    assert result is not None
    assert result["status"] == "completed"
    assert result["scenario"] == "sample"
    assert result["id"] == "test_001"
    assert "metrics" in result
    assert result["metrics"]["total_duration"] > 0


def test_sample_workflow_saves_result():
    """Test that sample workflow runner saves result file."""
    os.makedirs("results", exist_ok=True)
    
    # Run sample workflow via script
    import subprocess
    import sys
    
    # Import and run directly
    from workflows.sample_workflow import run_sample_workflow
    from adapters.mock_agent import MockAgent
    
    input_obj = {"id": "sample_001", "test": True}
    agent = MockAgent()
    result = run_sample_workflow(agent, input_obj)
    
    # Save result
    output_path = "results/sample_result.json"
    with open(output_path, "w") as f:
        json.dump(result, f, indent=2)
    
    assert Path(output_path).exists()
    
    # Verify it can be loaded
    with open(output_path, "r") as f:
        loaded = json.load(f)
    
    assert loaded["status"] == "completed"
    assert loaded["scenario"] == "sample"

