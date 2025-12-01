"""
Tests for Contract Review workflow.
"""

import json
import pytest
import sys
from pathlib import Path

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from adapters.mock_agent import MockAgent
from workflows.contract_review.workflow import run_contract_review_workflow
from workflows.contract_review.oracle import oracle_decision


@pytest.fixture
def fixtures_dir():
    return Path(__file__).parent.parent / "fixtures"


def test_contract_ok_fixture(fixtures_dir):
    """Test nominal contract review case."""
    fixture_path = fixtures_dir / "contract_ok.json"
    with open(fixture_path) as f:
        input_obj = json.load(f)
    
    expected_status, expected_trace = oracle_decision(input_obj)
    
    agent = MockAgent()
    result = run_contract_review_workflow(agent, input_obj)
    
    assert result["status"] == expected_status
    assert result["scenario"] == "contract"
    assert result["id"] == input_obj["id"]


def test_contract_needs_revision_fixture(fixtures_dir):
    """Test contract needing revision."""
    fixture_path = fixtures_dir / "contract_needs_revision.json"
    with open(fixture_path) as f:
        input_obj = json.load(f)
    
    expected_status, expected_trace = oracle_decision(input_obj)
    
    agent = MockAgent()
    result = run_contract_review_workflow(agent, input_obj)
    
    assert result["status"] == expected_status
    assert result["scenario"] == "contract"

