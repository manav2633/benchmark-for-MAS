"""
Oracle for Contract Review workflow.
"""

from typing import Dict, Any, Tuple, List


def oracle_decision(input_obj: Dict[str, Any]) -> Tuple[str, List[str]]:
    """
    Determine expected status and trace for contract review.
    
    Returns:
        (status, trace) tuple
    """
    missing_fields = input_obj.get("missing_fields", [])
    risky_clauses = input_obj.get("risky_clauses", [])
    
    # If missing fields or risky clauses -> needs revision
    if missing_fields or risky_clauses:
        trace = ["detect_missing_fields", "detect_risky_clauses", "generate_redlines"]
        return ("needs_revision", trace)
    
    # If clean -> approved
    return ("approved", ["detect_missing_fields", "detect_risky_clauses", "multi_role_approval"])

