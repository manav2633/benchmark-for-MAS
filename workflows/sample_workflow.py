"""
Sample workflow for smoke testing.
"""

import time
import json
from typing import Dict, Any
from adapters.mock_agent import MockAgent


def run_sample_workflow(agent: MockAgent, input_obj: Dict[str, Any], config: Dict[str, Any] = None) -> Dict[str, Any]:
    """Run a simple sample workflow."""
    config = config or {}
    start_time = time.time()
    timeline = []
    
    # Initialize
    agent.start()
    step_start = time.time()
    
    # Step 1: Process input
    response1 = agent.send({
        "action": "perform_step",
        "step": "initialize",
        "input": input_obj
    })
    step_end = time.time()
    timeline.append({
        "step": "initialize",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    # Step 2: Finalize
    step_start = time.time()
    response2 = agent.send({
        "action": "perform_step",
        "step": "finalize"
    })
    step_end = time.time()
    timeline.append({
        "step": "finalize",
        "start": step_start,
        "end": step_end,
        "duration": step_end - step_start
    })
    
    agent.finish()
    end_time = time.time()
    
    result = {
        "id": input_obj.get("id", "sample_001"),
        "scenario": "sample",
        "status": "completed",
        "trace": ["initialize", "finalize"],
        "actions": ["perform_step"],
        "agent_output": [response1, response2],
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
    
    return result


if __name__ == "__main__":
    # Simple runner for sample workflow
    import os
    os.makedirs("results", exist_ok=True)
    
    input_obj = {"id": "sample_001", "test": True}
    agent = MockAgent()
    result = run_sample_workflow(agent, input_obj)
    
    output_path = "results/sample_result.json"
    with open(output_path, "w") as f:
        json.dump(result, f, indent=2)
    
    print(f"Sample workflow completed. Result saved to: {output_path}")
    print(f"Status: {result['status']}")

