"""
PO Approval Workflow
"""

import time
from typing import Dict, Any
from adapters.mock_agent import MockAgent


def run_po_approval_workflow(agent: MockAgent, input_obj: Dict[str, Any], config: Dict[str, Any] = None) -> Dict[str, Any]:
    """Run PO approval workflow."""
    config = config or {}
    start_time = time.time()
    timeline = []
    trace = []
    actions = []
    
    agent.start()
    
    # Step 1: Budget check
    step_start = time.time()
    if input_obj.get("amount", 0) > input_obj.get("budget_available", 0):
        status = "rejected"
        trace.append("budget_check")
        actions.append("budget_validation")
        step_end = time.time()
        timeline.append({
            "step": "budget_check",
            "start": step_start,
            "end": step_end,
            "duration": step_end - step_start
        })
        agent.finish()
        end_time = time.time()
        return {
            "id": input_obj.get("id", "PO-UNKNOWN"),
            "scenario": "po",
            "status": status,
            "trace": trace,
            "actions": actions,
            "agent_output": [],
            "logs": agent.get_logs(),
            "metrics": {
                "start_time": start_time,
                "end_time": end_time,
                "total_duration": end_time - start_time,
                "decision_latency": end_time - start_time,
                "messages_exchanged": agent.message_count,
                "timeline": timeline
            }
        }
    
    trace.append("budget_check")
    actions.append("budget_validation")
    step_end = time.time()
    timeline.append({
        "step": "budget_check",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    # Step 2: Vendor check
    step_start = time.time()
    if input_obj.get("vendor_blacklisted", False):
        status = "rejected"
        trace.append("vendor_check")
        actions.append("vendor_validation")
        step_end = time.time()
        timeline.append({
            "step": "vendor_check",
            "start": step_start,
            "end": step_end,
            "duration": step_end - step_start
        })
        agent.finish()
        end_time = time.time()
        return {
            "id": input_obj.get("id", "PO-UNKNOWN"),
            "scenario": "po",
            "status": status,
            "trace": trace,
            "actions": actions,
            "agent_output": [],
            "logs": agent.get_logs(),
            "metrics": {
                "start_time": start_time,
                "end_time": end_time,
                "total_duration": end_time - start_time,
                "decision_latency": end_time - start_time,
                "messages_exchanged": agent.message_count,
                "timeline": timeline
            }
        }
    
    trace.append("vendor_check")
    actions.append("vendor_validation")
    step_end = time.time()
    timeline.append({
        "step": "vendor_check",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    # Step 3: Manager approval
    step_start = time.time()
    response = agent.send({
        "action": "request_manager_approval",
        "po_id": input_obj.get("id"),
        "amount": input_obj.get("amount"),
        "manager_id": input_obj.get("manager_id")
    })
    trace.append("manager_approval")
    actions.append("request_manager_approval")
    step_end = time.time()
    timeline.append({
        "step": "manager_approval",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    # Step 4: Finalize procurement
    step_start = time.time()
    finalize_response = agent.send({
        "action": "finalize_procurement",
        "po_id": input_obj.get("id")
    })
    trace.append("finalize_procurement")
    actions.append("finalize_procurement")
    step_end = time.time()
    timeline.append({
        "step": "finalize_procurement",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    agent.finish()
    end_time = time.time()
    
    return {
        "id": input_obj.get("id", "PO-UNKNOWN"),
        "scenario": "po",
        "status": "approved",
        "trace": trace,
        "actions": actions,
        "agent_output": [response, finalize_response],
        "logs": agent.get_logs(),
        "metrics": {
            "start_time": start_time,
            "end_time": end_time,
            "total_duration": end_time - start_time,
            "decision_latency": end_time - start_time,
            "messages_exchanged": agent.message_count,
            "timeline": timeline
        }
    }

