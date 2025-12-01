"""
Onboarding Workflow
"""

import time
from typing import Dict, Any
from adapters.mock_agent import MockAgent


def run_onboarding_workflow(agent: MockAgent, input_obj: Dict[str, Any], config: Dict[str, Any] = None) -> Dict[str, Any]:
    """Run onboarding workflow."""
    config = config or {}
    start_time = time.time()
    timeline = []
    trace = []
    actions = []
    agent_outputs = []
    
    agent.start()
    
    # Step 1: Background check (critical path)
    step_start = time.time()
    bg_response = agent.send({
        "action": "start_background_check",
        "employee_name": input_obj.get("employee_name"),
        "background_clear": input_obj.get("background_clear", True)
    })
    agent_outputs.append(bg_response)
    
    if not input_obj.get("background_clear", True):
        status = "failed"
        trace.append("background_check")
        actions.append("start_background_check")
        step_end = time.time()
        timeline.append({
            "step": "background_check",
            "start": step_start,
            "end": step_end,
            "duration": step_end - step_start
        })
        agent.finish()
        end_time = time.time()
        return {
            "id": input_obj.get("id", "ONBOARD-UNKNOWN"),
            "scenario": "onboarding",
            "status": status,
            "trace": trace,
            "actions": actions,
            "agent_output": agent_outputs,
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
    
    trace.append("background_check")
    actions.append("start_background_check")
    step_end = time.time()
    timeline.append({
        "step": "background_check",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    # Step 2: IT setup (parallel with facilities)
    step_start = time.time()
    if input_obj.get("it_setup_required", True):
        it_response = agent.send({
            "action": "perform_step",
            "step": "it_setup"
        })
        agent_outputs.append(it_response)
        trace.append("it_setup")
        actions.append("it_setup")
    step_end = time.time()
    timeline.append({
        "step": "it_setup",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    # Step 3: Facilities setup (parallel with IT)
    step_start = time.time()
    if input_obj.get("facilities_setup_required", True):
        fac_response = agent.send({
            "action": "perform_step",
            "step": "facilities_setup"
        })
        agent_outputs.append(fac_response)
        trace.append("facilities_setup")
        actions.append("facilities_setup")
    step_end = time.time()
    timeline.append({
        "step": "facilities_setup",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    # Step 4: Equipment order
    step_start = time.time()
    equip_response = agent.send({
        "action": "perform_step",
        "step": "equipment_order",
        "equipment": input_obj.get("equipment_needed", [])
    })
    agent_outputs.append(equip_response)
    trace.append("equipment_order")
    actions.append("equipment_order")
    step_end = time.time()
    timeline.append({
        "step": "equipment_order",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    agent.finish()
    end_time = time.time()
    
    return {
        "id": input_obj.get("id", "ONBOARD-UNKNOWN"),
        "scenario": "onboarding",
        "status": "completed",
        "trace": trace,
        "actions": actions,
        "agent_output": agent_outputs,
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

