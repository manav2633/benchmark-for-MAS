"""
Oracle for Loan Approval workflow.
"""

from typing import Dict, Any, Tuple, List


def oracle_decision(input_obj: Dict[str, Any]) -> Tuple[str, List[str]]:
    """
    Determine expected status and trace for loan approval.
    
    Returns:
        (status, trace) tuple
    """
    # Check documents
    if not input_obj.get("documents_complete", False):
        return ("escalated", ["document_validation"])
    
    # Check credit score
    credit_score = input_obj.get("credit_score", 0)
    if credit_score < 600:
        return ("rejected", ["document_validation", "credit_check"])
    
    if credit_score < 700:
        return ("escalated", ["document_validation", "credit_check", "clarifying_questions"])
    
    # High credit score -> approved
    return ("approved", ["document_validation", "credit_check", "approve_loan"])

