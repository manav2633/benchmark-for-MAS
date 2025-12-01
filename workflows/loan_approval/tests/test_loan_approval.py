"""
Tests for Loan Approval workflow.
"""

import json
import pytest
import sys
from pathlib import Path

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from adapters.mock_agent import MockAgent
from workflows.loan_approval.workflow import run_loan_approval_workflow
from workflows.loan_approval.oracle import oracle_decision


@pytest.fixture
def fixtures_dir():
    return Path(__file__).parent.parent / "fixtures"


def test_loan_ok_fixture(fixtures_dir):
    """Test nominal loan approval case."""
    fixture_path = fixtures_dir / "loan_ok.json"
    with open(fixture_path) as f:
        input_obj = json.load(f)
    
    expected_status, expected_trace = oracle_decision(input_obj)
    
    agent = MockAgent()
    result = run_loan_approval_workflow(agent, input_obj)
    
    assert result["status"] == expected_status
    assert result["scenario"] == "loan"
    assert result["id"] == input_obj["id"]


def test_loan_rejected_fixture(fixtures_dir):
    """Test rejected loan (low credit score)."""
    fixture_path = fixtures_dir / "loan_rejected.json"
    with open(fixture_path) as f:
        input_obj = json.load(f)
    
    expected_status, expected_trace = oracle_decision(input_obj)
    
    agent = MockAgent()
    result = run_loan_approval_workflow(agent, input_obj)
    
    assert result["status"] == expected_status
    assert result["scenario"] == "loan"


def test_loan_escalated_fixture(fixtures_dir):
    """Test escalated loan (incomplete documents)."""
    fixture_path = fixtures_dir / "loan_escalated.json"
    with open(fixture_path) as f:
        input_obj = json.load(f)
    
    expected_status, expected_trace = oracle_decision(input_obj)
    
    agent = MockAgent()
    result = run_loan_approval_workflow(agent, input_obj)
    
    assert result["status"] == expected_status
    assert result["scenario"] == "loan"

