"""
MockAgent: Deterministic mock agent for testing and development.
"""

import json
import time
import random
from typing import Dict, List, Any, Optional


class MockAgent:
    """Deterministic mock agent that simulates agent behavior."""
    
    def __init__(self, seed: Optional[int] = None):
        """Initialize mock agent with optional seed for reproducibility."""
        self.seed = seed
        if seed is not None:
            random.seed(seed)
        self.message_count = 0
        self.logs: List[str] = []
        self.started = False
        self._log("INIT", f"MockAgent initialized with seed={seed}")
    
    def start(self):
        """Start the agent."""
        self.started = True
        self._log("START", "Agent started")
        return {"status": "started"}
    
    def send(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Send a message to the agent and get a deterministic response."""
        if not self.started:
            self.start()
        
        self.message_count += 1
        action = message.get("action", "default")
        
        # Deterministic response mapping
        response = self._get_response(action, message)
        
        log_msg = f"AGENT_RESPONSE: {json.dumps(response)}"
        self._log("SEND", log_msg)
        
        return response
    
    def _get_response(self, action: str, message: Dict[str, Any]) -> Dict[str, Any]:
        """Get deterministic response based on action."""
        responses = {
            "request_manager_approval": {
                "response": "approved",
                "confidence": 0.95,
                "step_log": "Manager approval granted"
            },
            "finalize_procurement": {
                "response": "finalized",
                "confirmation_id": "CONF-123",
                "step_log": "Procurement finalized"
            },
            "evaluate_application": {
                "response": "approve",
                "score": message.get("credit_score", 700),
                "step_log": "Application evaluated"
            },
            "start_background_check": {
                "status": "clear" if message.get("background_clear", True) else "flagged",
                "step_log": "Background check completed"
            },
            "negotiate_expedite": {
                "expedite_possible": True,
                "cost_delta": 100.0,
                "step_log": "Expedite negotiation completed"
            },
            "find_alternate_supplier": {
                "suppliers": [{"id": "SUP-ALT-1", "score": 0.75}],
                "step_log": "Alternate suppliers found"
            },
            "perform_step": {
                "success": True,
                "step": message.get("step", "unknown"),
                "step_log": f"Step {message.get('step', 'unknown')} completed"
            },
            "classify_severity": {
                "severity": message.get("severity", "medium"),
                "step_log": "Severity classified"
            },
            "triage_ticket": {
                "ticket_id": f"TICKET-{self.message_count:04d}",
                "priority": message.get("priority", "normal"),
                "step_log": "Ticket triaged"
            },
            "detect_risky_clauses": {
                "risky_clauses": message.get("risky_clauses", []),
                "step_log": "Risky clauses detected"
            },
            "generate_redlines": {
                "redlines": message.get("redlines", []),
                "version": message.get("version", 1),
                "step_log": "Redlines generated"
            }
        }
        
        if action in responses:
            return responses[action]
        
        # Default response
        return {
            "response": "MOCK_AGENT_PROCESSED",
            "original_input": message,
            "step_log": f"Processed action: {action}"
        }
    
    def finish(self):
        """Finish the agent session."""
        self._log("FINISH", "Agent finished")
        return {"status": "finished"}
    
    def get_logs(self) -> List[str]:
        """Get all logs."""
        return self.logs.copy()
    
    def _log(self, level: str, message: str):
        """Internal logging."""
        timestamp = time.time()
        log_entry = f"[{timestamp:.3f}] {level}: {message}"
        self.logs.append(log_entry)

