"""
RealAgent wrapper that makes adapters compatible with MockAgent interface.
"""

import time
from typing import Dict, Any, List
from typing import Protocol

class AgentProtocol(Protocol):
    """Protocol for agent-like objects."""
    def send_message(self, agent_id: str, message: dict) -> dict: ...


class RealAgent:
    """Wrapper that makes FrameworkAdapter compatible with MockAgent interface."""
    
    def __init__(self, adapter, agent_id: str):
        self.adapter = adapter
        self.agent_id = agent_id
        self.message_count = 0
        self.logs: List[str] = []
        self.started = False
    
    def start(self):
        """Start the agent."""
        self.started = True
        self._log("START", "Agent started")
        return {"status": "started"}
    
    def send(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Send a message to the agent."""
        if not self.started:
            self.start()
        
        self.message_count += 1
        response = self.adapter.send_message(self.agent_id, message)
        
        # Extract token info if present
        tokens = response.pop("_tokens", None)
        cost = response.pop("_cost", None)
        model = response.pop("_model", None)
        
        log_msg = f"AGENT_RESPONSE: {response}"
        if tokens:
            log_msg += f" [tokens={tokens['total_tokens']}, cost=${cost:.6f}]"
        self._log("SEND", log_msg)
        
        return response
    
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

