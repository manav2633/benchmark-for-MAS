"""
Tests for Supply Chain Exception workflow.
"""

import json
import pytest
import sys
from pathlib import Path

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from adapters.mock_agent import MockAgent
from workflows.sc_exception.workflow import run_sc_exception_workflow
from workflows.sc_exception.oracle import oracle_decision


@pytest.fixture
def fixtures_dir():
    return Path(__file__).parent.parent / "fixtures"


def test_sc_ok_fixture(fixtures_dir):
    """Test nominal SC exception case."""
    fixture_path = fixtures_dir / "sc_ok.json"
    with open(fixture_path) as f:
        input_obj = json.load(f)
    
    expected_status, expected_trace = oracle_decision(input_obj)
    
    agent = MockAgent()
    result = run_sc_exception_workflow(agent, input_obj)
    
    assert result["status"] == expected_status
    assert result["scenario"] == "sc"
    assert result["id"] == input_obj["id"]


def test_sc_escalated_fixture(fixtures_dir):
    """Test escalated SC exception."""
    fixture_path = fixtures_dir / "sc_escalated.json"
    with open(fixture_path) as f:
        input_obj = json.load(f)
    
    expected_status, expected_trace = oracle_decision(input_obj)
    
    agent = MockAgent()
    result = run_sc_exception_workflow(agent, input_obj)
    
    assert result["status"] == expected_status
    assert result["scenario"] == "sc"

