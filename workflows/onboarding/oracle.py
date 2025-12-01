"""
Oracle for Onboarding workflow.
"""

from typing import Dict, Any, Tuple, List


def oracle_decision(input_obj: Dict[str, Any]) -> Tuple[str, List[str]]:
    """
    Determine expected status and trace for onboarding.
    
    Returns:
        (status, trace) tuple
    """
    # Check background check
    if not input_obj.get("background_clear", True):
        return ("failed", ["background_check"])
    
    # If background clear, should complete all steps
    trace = ["it_setup", "facilities_setup", "background_check", "equipment_order"]
    return ("completed", trace)

