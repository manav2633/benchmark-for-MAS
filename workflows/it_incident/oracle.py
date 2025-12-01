"""
Oracle for IT Incident workflow.
"""

from typing import Dict, Any, Tuple, List


def oracle_decision(input_obj: Dict[str, Any]) -> Tuple[str, List[str]]:
    """
    Determine expected status and trace for IT incident.
    
    Returns:
        (status, trace) tuple
    """
    # If auto-remediable and no on-call needed -> resolved
    if input_obj.get("auto_remediable", False) and not input_obj.get("requires_oncall", False):
        return ("resolved", ["classify_severity", "triage_ticket", "automated_remediation"])
    
    # If requires on-call -> escalated
    if input_obj.get("requires_oncall", False):
        return ("escalated", ["classify_severity", "triage_ticket", "escalate_oncall"])
    
    # Default: resolved with remediation
    return ("resolved", ["classify_severity", "triage_ticket", "automated_remediation"])

