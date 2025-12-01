"""
Tests for Onboarding workflow.
"""

import json
import pytest
import sys
from pathlib import Path

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from adapters.mock_agent import MockAgent
from workflows.onboarding.workflow import run_onboarding_workflow
from workflows.onboarding.oracle import oracle_decision


@pytest.fixture
def fixtures_dir():
    return Path(__file__).parent.parent / "fixtures"


def test_onboarding_ok_fixture(fixtures_dir):
    """Test nominal onboarding case."""
    fixture_path = fixtures_dir / "onboarding_ok.json"
    with open(fixture_path) as f:
        input_obj = json.load(f)
    
    expected_status, expected_trace = oracle_decision(input_obj)
    
    agent = MockAgent()
    result = run_onboarding_workflow(agent, input_obj)
    
    assert result["status"] == expected_status
    assert result["scenario"] == "onboarding"
    assert result["id"] == input_obj["id"]


def test_onboarding_failed_fixture(fixtures_dir):
    """Test failed onboarding (background check failed)."""
    fixture_path = fixtures_dir / "onboarding_failed.json"
    with open(fixture_path) as f:
        input_obj = json.load(f)
    
    expected_status, expected_trace = oracle_decision(input_obj)
    
    agent = MockAgent()
    result = run_onboarding_workflow(agent, input_obj)
    
    assert result["status"] == expected_status
    assert result["scenario"] == "onboarding"

