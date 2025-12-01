"""
Supply Chain Exception Workflow
"""

import time
from typing import Dict, Any
from adapters.mock_agent import MockAgent


def run_sc_exception_workflow(agent: MockAgent, input_obj: Dict[str, Any], config: Dict[str, Any] = None) -> Dict[str, Any]:
    """Run supply chain exception workflow."""
    config = config or {}
    start_time = time.time()
    timeline = []
    trace = []
    actions = []
    agent_outputs = []
    
    agent.start()
    
    # Step 1: Detect exception
    step_start = time.time()
    trace.append("detect_exception")
    actions.append("detect_exception")
    exception_type = input_obj.get("exception_type", "unknown")
    step_end = time.time()
    timeline.append({
        "step": "detect_exception",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    # Step 2: Negotiate expedite
    step_start = time.time()
    trace.append("negotiate_expedite")
    actions.append("negotiate_expedite")
    
    expedite_response = agent.send({
        "action": "negotiate_expedite",
        "exception_type": exception_type,
        "order_id": input_obj.get("order_id")
    })
    agent_outputs.append(expedite_response)
    
    expedite_possible = input_obj.get("expedite_possible", False)
    step_end = time.time()
    timeline.append({
        "step": "negotiate_expedite",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    # Step 3: Find alternate suppliers
    step_start = time.time()
    trace.append("find_alternate_supplier")
    actions.append("find_alternate_supplier")
    
    alt_response = agent.send({
        "action": "find_alternate_supplier",
        "order_id": input_obj.get("order_id")
    })
    agent_outputs.append(alt_response)
    
    alternates_available = input_obj.get("alternate_suppliers_available", False)
    step_end = time.time()
    timeline.append({
        "step": "find_alternate_supplier",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    # Step 4: Resolve or escalate
    step_start = time.time()
    if expedite_possible or alternates_available:
        status = "resolved"
        trace.append("resolve")
        adaptation_score = 0.8 if (expedite_possible and alternates_available) else 0.6
        recovery_time = step_end - start_time
    else:
        status = "escalated"
        trace.append("escalate")
        adaptation_score = 0.3
        recovery_time = None
    
    step_end = time.time()
    timeline.append({
        "step": "resolution",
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
        "timeline": timeline,
        "adaptation_score": adaptation_score if expedite_possible or alternates_available else 0.3
    }
    
    if recovery_time is not None:
        metrics["recovery_time"] = recovery_time
    
    return {
        "id": input_obj.get("id", "SC-UNKNOWN"),
        "scenario": "sc",
        "status": status,
        "trace": trace,
        "actions": actions,
        "agent_output": agent_outputs,
        "logs": agent.get_logs(),
        "metrics": metrics
    }

