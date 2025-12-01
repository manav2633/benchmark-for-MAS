"""
Tests for adapter API conformance.
"""

import os
import pytest
from adapters import get_adapter
from adapters.mock_agent import MockAgent
from adapters.langgraph_adapter import LangGraphAdapter
from adapters.crewai_adapter import CrewAAdapter


def test_mock_agent_api():
    """Test that MockAgent implements required API."""
    agent = MockAgent()
    
    # Test start
    result = agent.start()
    assert result is not None
    
    # Test send
    response = agent.send({"action": "test"})
    assert response is not None
    assert "response" in response or "step_log" in response
    
    # Test finish
    result = agent.finish()
    assert result is not None
    
    # Test get_logs
    logs = agent.get_logs()
    assert isinstance(logs, list)
    assert len(logs) > 0


def test_langgraph_adapter_mock_mode():
    """Test LangGraph adapter in mock mode."""
    adapter = LangGraphAdapter({}, mock_mode=True)
    
    # Test start_agent
    agent_id = adapter.start_agent({"role": "test"})
    assert agent_id is not None
    
    # Test send_message
    response = adapter.send_message(agent_id, {"action": "test"})
    assert response is not None
    
    # Test run_workflow (mock)
    from workflows.po_approval.workflow import run_po_approval_workflow
    import json
    
    input_obj = json.load(open("workflows/po_approval/fixtures/po_ok.json"))
    result = adapter.run_workflow(run_po_approval_workflow, (input_obj,))
    
    assert result is not None
    assert result["scenario"] == "po"
    
    # Test collect_logs
    if adapter.runs:
        run_id = list(adapter.runs.keys())[0]
        logs = adapter.collect_logs(run_id)
        assert logs is not None


def test_crewai_adapter_mock_mode():
    """Test CrewAI adapter in mock mode."""
    adapter = CrewAAdapter({}, mock_mode=True)
    
    # Test start_agent
    agent_id = adapter.start_agent({"role": "test"})
    assert agent_id is not None
    
    # Test send_message
    response = adapter.send_message(agent_id, {"action": "test"})
    assert response is not None
    
    # Test run_workflow (mock)
    from workflows.po_approval.workflow import run_po_approval_workflow
    import json
    
    input_obj = json.load(open("workflows/po_approval/fixtures/po_ok.json"))
    result = adapter.run_workflow(run_po_approval_workflow, (input_obj,))
    
    assert result is not None
    assert result["scenario"] == "po"


def test_adapter_registry():
    """Test adapter registry."""
    from adapters import get_adapter
    
    # Test mock adapter
    mock_adapter = get_adapter("mock")
    assert mock_adapter is not None
    
    # Test langgraph adapter
    langgraph_adapter = get_adapter("langgraph", {}, mock_mode=True)
    assert isinstance(langgraph_adapter, LangGraphAdapter)
    
    # Test crewai adapter
    crewai_adapter = get_adapter("crewai", {}, mock_mode=True)
    assert isinstance(crewai_adapter, CrewAAdapter)


@pytest.mark.skipif(
    os.getenv("RUN_REAL_TESTS") != "1",
    reason="REAL_MODE tests require RUN_REAL_TESTS=1 and API keys"
)
def test_langgraph_adapter_real_mode():
    """Test LangGraph adapter in REAL mode (requires API keys)."""
    import os
    if not os.getenv("LANGGRAPH_TOKEN") or not os.getenv("OPENAI_API_KEY"):
        pytest.skip("Missing API keys for REAL_MODE test")
    
    adapter = LangGraphAdapter({"mock_mode": False}, mock_mode=False)
    # Just test initialization, don't make actual calls
    assert adapter.mock_mode == False


@pytest.mark.skipif(
    os.getenv("RUN_REAL_TESTS") != "1",
    reason="REAL_MODE tests require RUN_REAL_TESTS=1 and API keys"
)
def test_crewai_adapter_real_mode():
    """Test CrewAI adapter in REAL mode (requires API keys)."""
    import os
    if not os.getenv("CREWAI_API_KEY") or not os.getenv("OPENAI_API_KEY"):
        pytest.skip("Missing API keys for REAL_MODE test")
    
    adapter = CrewAAdapter({"mock_mode": False}, mock_mode=False)
    # Just test initialization, don't make actual calls
    assert adapter.mock_mode == False

