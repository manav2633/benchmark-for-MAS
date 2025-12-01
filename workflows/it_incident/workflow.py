"""
IT Incident Workflow
"""

import time
from typing import Dict, Any
from adapters.mock_agent import MockAgent


def run_it_incident_workflow(agent: MockAgent, input_obj: Dict[str, Any], config: Dict[str, Any] = None) -> Dict[str, Any]:
    """Run IT incident workflow."""
    config = config or {}
    start_time = time.time()
    timeline = []
    trace = []
    actions = []
    agent_outputs = []
    
    agent.start()
    
    # Step 1: Classify severity
    step_start = time.time()
    severity = input_obj.get("severity", "medium")
    severity_response = agent.send({
        "action": "classify_severity",
        "incident_description": input_obj.get("incident_description"),
        "severity": severity
    })
    agent_outputs.append(severity_response)
    trace.append("classify_severity")
    actions.append("classify_severity")
    step_end = time.time()
    timeline.append({
        "step": "classify_severity",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    # Step 2: Triage ticket
    step_start = time.time()
    triage_response = agent.send({
        "action": "triage_ticket",
        "incident_id": input_obj.get("id"),
        "severity": severity,
        "priority": "high" if severity == "high" else "normal"
    })
    agent_outputs.append(triage_response)
    ticket_id = triage_response.get("ticket_id", f"TICKET-{input_obj.get('id', 'UNKNOWN')}")
    trace.append("triage_ticket")
    actions.append("triage_ticket")
    step_end = time.time()
    timeline.append({
        "step": "triage_ticket",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    # Step 3: Automated remediation or escalation
    step_start = time.time()
    auto_remediable = input_obj.get("auto_remediable", False)
    requires_oncall = input_obj.get("requires_oncall", False)
    
    if auto_remediable and not requires_oncall:
        # Automated remediation
        remed_response = agent.send({
            "action": "perform_step",
            "step": "automated_remediation"
        })
        agent_outputs.append(remed_response)
        trace.append("automated_remediation")
        actions.append("automated_remediation")
        status = "resolved"
    elif requires_oncall:
        # Escalate to on-call
        trace.append("escalate_oncall")
        actions.append("escalate_oncall")
        status = "escalated"
    else:
        # Default remediation attempt
        remed_response = agent.send({
            "action": "perform_step",
            "step": "automated_remediation"
        })
        agent_outputs.append(remed_response)
        trace.append("automated_remediation")
        actions.append("automated_remediation")
        status = "resolved"
    
    step_end = time.time()
    timeline.append({
        "step": "remediation_or_escalation",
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
        "ticket_id": ticket_id
    }
    
    return {
        "id": input_obj.get("id", "IT-UNKNOWN"),
        "scenario": "it",
        "status": status,
        "trace": trace,
        "actions": actions,
        "agent_output": agent_outputs,
        "logs": agent.get_logs(),
        "metrics": metrics
    }

