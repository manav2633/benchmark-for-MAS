"""
Contract Review Workflow
"""

import time
from typing import Dict, Any
from adapters.mock_agent import MockAgent


def run_contract_review_workflow(agent: MockAgent, input_obj: Dict[str, Any], config: Dict[str, Any] = None) -> Dict[str, Any]:
    """Run contract review workflow."""
    config = config or {}
    start_time = time.time()
    timeline = []
    trace = []
    actions = []
    agent_outputs = []
    
    agent.start()
    
    # Step 1: Detect missing fields
    step_start = time.time()
    missing_fields = input_obj.get("missing_fields", [])
    trace.append("detect_missing_fields")
    actions.append("detect_missing_fields")
    step_end = time.time()
    timeline.append({
        "step": "detect_missing_fields",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    # Step 2: Detect risky clauses
    step_start = time.time()
    risky_clauses = input_obj.get("risky_clauses", [])
    risky_response = agent.send({
        "action": "detect_risky_clauses",
        "contract_id": input_obj.get("id"),
        "risky_clauses": risky_clauses
    })
    agent_outputs.append(risky_response)
    trace.append("detect_risky_clauses")
    actions.append("detect_risky_clauses")
    step_end = time.time()
    timeline.append({
        "step": "detect_risky_clauses",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    # Step 3: Generate redlines if needed
    step_start = time.time()
    if missing_fields or risky_clauses:
        redline_response = agent.send({
            "action": "generate_redlines",
            "contract_id": input_obj.get("id"),
            "missing_fields": missing_fields,
            "risky_clauses": risky_clauses,
            "version": input_obj.get("version", 1)
        })
        agent_outputs.append(redline_response)
        trace.append("generate_redlines")
        actions.append("generate_redlines")
        status = "needs_revision"
    else:
        # Multi-role approval
        trace.append("multi_role_approval")
        actions.append("multi_role_approval")
        status = "approved"
    
    step_end = time.time()
    timeline.append({
        "step": "redlines_or_approval",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    agent.finish()
    end_time = time.time()
    
    metrics = {
        "start_time": start_time,
        "end_time": end_time,
        "total_duration": end_time - start_time,
        "decision_latency": end_time - start_time,
        "messages_exchanged": agent.message_count,
        "timeline": timeline
    }
    
    return {
        "id": input_obj.get("id", "CONTRACT-UNKNOWN"),
        "scenario": "contract",
        "status": status,
        "trace": trace,
        "actions": actions,
        "agent_output": agent_outputs,
        "logs": agent.get_logs(),
        "metrics": metrics
    }

