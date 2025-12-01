"""
Oracle for PO Approval workflow.
"""

from typing import Dict, Any, Tuple, List


def oracle_decision(input_obj: Dict[str, Any]) -> Tuple[str, List[str]]:
    """
    Determine expected status and trace for PO approval.
    
    Returns:
        (status, trace) tuple
    """
    # Check budget
    if input_obj.get("amount", 0) > input_obj.get("budget_available", 0):
        return ("rejected", ["budget_check"])
    
    # Check vendor blacklist
    if input_obj.get("vendor_blacklisted", False):
        return ("rejected", ["budget_check", "vendor_check"])
    
    # If all checks pass, should be approved
    return ("approved", ["budget_check", "vendor_check", "manager_approval", "finalize_procurement"])

