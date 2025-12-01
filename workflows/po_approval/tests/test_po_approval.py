"""
Tests for PO Approval workflow.
"""

import json
import pytest
import sys
from pathlib import Path

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from adapters.mock_agent import MockAgent
from workflows.po_approval.workflow import run_po_approval_workflow
from workflows.po_approval.oracle import oracle_decision


@pytest.fixture
def fixtures_dir():
    return Path(__file__).parent.parent / "fixtures"


def test_po_ok_fixture(fixtures_dir):
    """Test nominal PO approval case."""
    fixture_path = fixtures_dir / "po_ok.json"
    with open(fixture_path) as f:
        input_obj = json.load(f)
    
    expected_status, expected_trace = oracle_decision(input_obj)
    
    agent = MockAgent()
    result = run_po_approval_workflow(agent, input_obj)
    
    assert result["status"] == expected_status
    assert result["scenario"] == "po"
    assert result["id"] == input_obj["id"]


def test_po_rejected_fixture(fixtures_dir):
    """Test rejected PO (budget exceeded)."""
    fixture_path = fixtures_dir / "po_rejected.json"
    with open(fixture_path) as f:
        input_obj = json.load(f)
    
    expected_status, expected_trace = oracle_decision(input_obj)
    
    agent = MockAgent()
    result = run_po_approval_workflow(agent, input_obj)
    
    assert result["status"] == expected_status
    assert result["scenario"] == "po"


def test_po_blacklisted_fixture(fixtures_dir):
    """Test rejected PO (blacklisted vendor)."""
    fixture_path = fixtures_dir / "po_blacklisted.json"
    with open(fixture_path) as f:
        input_obj = json.load(f)
    
    expected_status, expected_trace = oracle_decision(input_obj)
    
    agent = MockAgent()
    result = run_po_approval_workflow(agent, input_obj)
    
    assert result["status"] == expected_status
    assert result["scenario"] == "po"

