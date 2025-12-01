"""
CrewAI adapter for multi-agent workflows with REAL_MODE support.
"""

import json
import os
import time
import uuid
import requests
from typing import Dict, Any, Optional, List
from adapters.mock_agent import MockAgent
from adapters.real_agent import RealAgent
from adapters.utils import (
    estimate_tokens, count_tokens, estimate_cost,
    exponential_backoff_retry, mask_secret
)


class FrameworkAdapter:
    """Base interface for framework adapters."""
    
    def __init__(self, config: dict, mock_mode: bool = True):
        self.config = config
        self.mock_mode = mock_mode
        self.agents: Dict[str, Any] = {}
        self.runs: Dict[str, Dict[str, Any]] = {}
        self.api_calls: List[Dict[str, Any]] = []
    
    def start_agent(self, role_spec: dict) -> str:
        """Start an agent with given role specification."""
        raise NotImplementedError
    
    def send_message(self, agent_id: str, message: dict) -> dict:
        """Send a message to an agent."""
        raise NotImplementedError
    
    def run_workflow(self, workflow_callable, workflow_args: tuple, max_steps: int = 50, run_id: str = None) -> dict:
        """Run a workflow using this adapter."""
        raise NotImplementedError
    
    def collect_logs(self, run_id: str) -> dict:
        """Collect logs for a run."""
        raise NotImplementedError


class CrewAAdapter(FrameworkAdapter):
    """Adapter for CrewAI framework with REAL_MODE support."""
    
    def __init__(self, config: dict, mock_mode: bool = True):
        super().__init__(config, mock_mode)
        self.config = config
        self.mock_mode = mock_mode or config.get("mock_mode", True)
        self.api_calls = []
        self.cost_rates = config.get("cost_rates", {"default": 0.00002})
        self.retry_policy = config.get("retry_policy", {
            "max_retries": 5,
            "base_delay": 1.0,
            "max_delay": 60.0,
            "exponential_base": 2.0,
            "jitter": True
        })
        
        if not self.mock_mode:
            self._check_real_mode_requirements()
            self._init_real_client()
        else:
            self.mock_agent = MockAgent()
    
    def _check_real_mode_requirements(self):
        """Check if required environment variables are set for real mode."""
        required_vars = ["CREWAI_API_KEY", "OPENAI_API_KEY"]
        missing = [var for var in required_vars if not os.getenv(var)]
        if missing:
            raise ValueError(
                f"REAL_MODE requires environment variables: {', '.join(missing)}. "
                f"Please set them in configs/.env. See configs/.env.example for template."
            )
    
    def _init_real_client(self):
        """Initialize real API client."""
        try:
            # Try to import OpenAI SDK (CrewAI typically uses OpenAI)
            import openai
            self.openai_client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            self.model = self.config.get("default_llm", "gpt-3.5-turbo")
            if self.model == "openai":
                self.model = "gpt-3.5-turbo"
            self.crewai_api_key = os.getenv("CREWAI_API_KEY")
            self.crewai_endpoint = self.config.get("api_endpoint", "https://api.crewai.com")
        except ImportError:
            raise NotImplementedError(
                "REAL_MODE requires 'openai' package. Install with: pip install openai"
            )
        except Exception as e:
            raise ValueError(f"Failed to initialize OpenAI client: {e}")
    
    def _call_llm_with_retry(self, prompt: str, model: str = None) -> Dict[str, Any]:
        """Call LLM with retry logic and token counting."""
        model = model or self.model
        start_time = time.time()
        
        def _make_request():
            response = self.openai_client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )
            return response
        
        try:
            response = exponential_backoff_retry(
                _make_request,
                max_retries=self.retry_policy.get("max_retries", 5),
                base_delay=self.retry_policy.get("base_delay", 1.0),
                max_delay=self.retry_policy.get("max_delay", 60.0),
                exponential_base=self.retry_policy.get("exponential_base", 2.0),
                jitter=self.retry_policy.get("jitter", True)
            )
            
            # Extract token usage from response
            if hasattr(response, 'usage'):
                prompt_tokens = response.usage.prompt_tokens
                completion_tokens = response.usage.completion_tokens
                total_tokens = response.usage.total_tokens
            else:
                # Fallback estimation
                prompt_tokens = estimate_tokens(prompt)
                completion_tokens = estimate_tokens(response.choices[0].message.content)
                total_tokens = prompt_tokens + completion_tokens
            
            content = response.choices[0].message.content
            cost = estimate_cost(total_tokens, model, self.cost_rates)
            
            # Log API call
            api_call = {
                "timestamp": time.time(),
                "adapter": "crewai",
                "api_request_id": getattr(response, 'id', str(uuid.uuid4())),
                "model": model,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": total_tokens,
                "estimated_cost": cost,
                "duration": time.time() - start_time
            }
            self.api_calls.append(api_call)
            
            return {
                "content": content,
                "tokens": {
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                    "total_tokens": total_tokens
                },
                "cost": cost,
                "model": model,
                "api_request_id": api_call["api_request_id"]
            }
        except Exception as e:
            # Log failed call
            api_call = {
                "timestamp": time.time(),
                "adapter": "crewai",
                "api_request_id": None,
                "model": model,
                "error": str(e),
                "duration": time.time() - start_time
            }
            self.api_calls.append(api_call)
            raise
    
    def start_agent(self, role_spec: dict) -> str:
        """Start a CrewAI agent."""
        if self.mock_mode:
            agent_id = f"crewai_agent_{len(self.agents)}"
            self.agents[agent_id] = self.mock_agent
            self.mock_agent.start()
            return agent_id
        else:
            agent_id = f"crewai_agent_{len(self.agents)}"
            self.agents[agent_id] = {"role": role_spec, "started": True}
            return agent_id
    
    def send_message(self, agent_id: str, message: dict) -> dict:
        """Send a message to a CrewAI agent."""
        if self.mock_mode:
            if agent_id not in self.agents:
                raise ValueError(f"Agent {agent_id} not found")
            return self.agents[agent_id].send(message)
        else:
            # REAL_MODE: Call LLM
            if agent_id not in self.agents:
                raise ValueError(f"Agent {agent_id} not found")
            
            # Convert message to prompt
            prompt = json.dumps(message, indent=2)
            llm_response = self._call_llm_with_retry(prompt)
            
            # Parse response into expected format
            try:
                parsed = json.loads(llm_response["content"])
            except:
                # If not JSON, wrap in response format
                parsed = {
                    "response": llm_response["content"],
                    "step_log": "LLM response processed"
                }
            
            # Add token info
            parsed["_tokens"] = llm_response["tokens"]
            parsed["_cost"] = llm_response["cost"]
            parsed["_model"] = llm_response["model"]
            
            return parsed
    
    def run_workflow(self, workflow_callable, workflow_args: tuple, max_steps: int = 50, run_id: str = None) -> dict:
        """Run a workflow using CrewAI adapter."""
        if run_id is None:
            run_id = f"crewai_{uuid.uuid4().hex[:8]}"
        
        if self.mock_mode:
            # Use mock agent to run workflow
            agent = MockAgent()
            agent.start()
            result = workflow_callable(agent, *workflow_args)
            
            # Store run info
            self.runs[run_id] = {
                "result": result,
                "logs": agent.get_logs(),
                "api_calls": []
            }
            
            # Save to results directory
            os.makedirs("results/adapters_test/crewai", exist_ok=True)
            output_path = f"results/adapters_test/crewai/{run_id}.json"
            with open(output_path, "w") as f:
                json.dump(result, f, indent=2)
            
            return result
        else:
            # REAL_MODE: Run workflow with real LLM
            agent_id = self.start_agent({"role": "workflow_agent"})
            agent = RealAgent(self, agent_id)  # Wrap adapter to match MockAgent interface
            
            try:
                result = workflow_callable(agent, *workflow_args)
                
                # Add token usage and cost to metrics
                total_tokens = sum(call.get("total_tokens", 0) for call in self.api_calls)
                total_cost = sum(call.get("estimated_cost", 0) for call in self.api_calls)
                
                if "metrics" not in result:
                    result["metrics"] = {}
                
                result["metrics"]["token_usage"] = {
                    "total_tokens": total_tokens,
                    "total_cost": total_cost,
                    "api_calls": len(self.api_calls)
                }
                result["metrics"]["api_calls"] = self.api_calls
                
                # Store run info
                self.runs[run_id] = {
                    "result": result,
                    "logs": [],
                    "api_calls": self.api_calls
                }
                
                # Save to results directory
                os.makedirs("results/crewai/{model}/{scenario}".format(
                    model=self.model.replace(".", "_"),
                    scenario=result.get("scenario", "unknown")
                ), exist_ok=True)
                output_path = f"results/crewai/{self.model.replace('.', '_')}/{result.get('scenario', 'unknown')}/{run_id}.json"
                with open(output_path, "w") as f:
                    json.dump(result, f, indent=2)
                
                return result
            except Exception as e:
                # Save error result
                error_result = {
                    "id": run_id,
                    "scenario": workflow_args[0].get("id", "unknown") if workflow_args else "unknown",
                    "status": "failed",
                    "error": str(e),
                    "api_calls": self.api_calls
                }
                
                error_path = f"results/crewai/errors/{run_id}_error.json"
                os.makedirs(os.path.dirname(error_path), exist_ok=True)
                with open(error_path, "w") as f:
                    json.dump(error_result, f, indent=2)
                
                raise
    
    def collect_logs(self, run_id: str) -> dict:
        """Collect logs for a run."""
        if run_id in self.runs:
            return self.runs[run_id]
        return {"logs": [], "result": None, "api_calls": []}
