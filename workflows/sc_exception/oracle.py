"""
Oracle for Supply Chain Exception workflow.
"""

from typing import Dict, Any, Tuple, List


def oracle_decision(input_obj: Dict[str, Any]) -> Tuple[str, List[str]]:
    """
    Determine expected status and trace for SC exception.
    
    Returns:
        (status, trace) tuple
    """
    exception_type = input_obj.get("exception_type", "")
    
    # If expedite possible and alternates available -> resolved
    if input_obj.get("expedite_possible", False) and input_obj.get("alternate_suppliers_available", False):
        return ("resolved", ["detect_exception", "negotiate_expedite", "find_alternate_supplier", "resolve"])
    
    # If no expedite and no alternates -> escalated
    if not input_obj.get("expedite_possible", False) and not input_obj.get("alternate_suppliers_available", False):
        return ("escalated", ["detect_exception", "negotiate_expedite", "find_alternate_supplier"])
    
    # Partial resolution
    return ("resolved", ["detect_exception", "negotiate_expedite", "find_alternate_supplier", "resolve"])

