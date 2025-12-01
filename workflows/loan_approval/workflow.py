"""
Loan Approval Workflow
"""

import time
from typing import Dict, Any
from adapters.mock_agent import MockAgent


def run_loan_approval_workflow(agent: MockAgent, input_obj: Dict[str, Any], config: Dict[str, Any] = None) -> Dict[str, Any]:
    """Run loan approval workflow."""
    config = config or {}
    start_time = time.time()
    timeline = []
    trace = []
    actions = []
    agent_outputs = []
    
    agent.start()
    
    # Step 1: Document validation
    step_start = time.time()
    if not input_obj.get("documents_complete", False):
        status = "escalated"
        trace.append("document_validation")
        actions.append("validate_documents")
        step_end = time.time()
        timeline.append({
            "step": "document_validation",
            "start": step_start,
            "end": step_end,
            "duration": step_end - step_start
        })
        agent.finish()
        end_time = time.time()
        return {
            "id": input_obj.get("id", "LOAN-UNKNOWN"),
            "scenario": "loan",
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
    
    trace.append("document_validation")
    actions.append("validate_documents")
    step_end = time.time()
    timeline.append({
        "step": "document_validation",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    # Step 2: Credit check
    step_start = time.time()
    credit_score = input_obj.get("credit_score", 0)
    trace.append("credit_check")
    actions.append("evaluate_application")
    
    response = agent.send({
        "action": "evaluate_application",
        "credit_score": credit_score,
        "loan_amount": input_obj.get("loan_amount"),
        "income": input_obj.get("income")
    })
    agent_outputs.append(response)
    
    step_end = time.time()
    timeline.append({
        "step": "credit_check",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    # Step 3: Decision based on credit score
    step_start = time.time()
    if credit_score < 600:
        status = "rejected"
        trace.append("reject_loan")
    elif credit_score < 700:
        status = "escalated"
        trace.append("clarifying_questions")
        # Ask clarifying questions
        q_response = agent.send({
            "action": "perform_step",
            "step": "clarifying_questions"
        })
        agent_outputs.append(q_response)
    else:
        status = "approved"
        trace.append("approve_loan")
    
    step_end = time.time()
    timeline.append({
        "step": "decision",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    agent.finish()
    end_time = time.time()
    
    return {
        "id": input_obj.get("id", "LOAN-UNKNOWN"),
        "scenario": "loan",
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

