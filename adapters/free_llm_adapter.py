"""
Free/Alternative LLM adapter supporting multiple providers with free tiers.
Supports: Groq, Hugging Face, Together AI, Google Gemini, Ollama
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


class FreeLLMAdapter:
    """Adapter for free/alternative LLM providers."""
    
    def __init__(self, config: dict, mock_mode: bool = True):
        self.config = config
        self.mock_mode = mock_mode or config.get("mock_mode", True)
        self.api_calls = []
        self.cost_rates = config.get("cost_rates", {"default": 0.0})  # Free!
        self.retry_policy = config.get("retry_policy", {
            "max_retries": 3,
            "base_delay": 1.0,
            "max_delay": 30.0,
            "exponential_base": 2.0,
            "jitter": True
        })
        self.provider = config.get("provider", "groq")  # groq, huggingface, together, gemini, ollama
        self.model = config.get("default_llm", "llama-3.1-8b-instant")  # Groq default
        
        if not self.mock_mode:
            self._init_client()
        else:
            self.mock_agent = MockAgent()
    
    def _init_client(self):
        """Initialize client based on provider."""
        if self.provider == "groq":
            self.api_key = os.getenv("GROQ_API_KEY")
            if not self.api_key:
                raise ValueError("GROQ_API_KEY not set in configs/.env")
            # Groq uses OpenAI-compatible API
            self.base_url = "https://api.groq.com/openai/v1"
            # Verify API key by trying to list models
            try:
                headers = {"Authorization": f"Bearer {self.api_key}"}
                response = requests.get(f"{self.base_url}/models", headers=headers, timeout=10)
                if response.status_code == 401:
                    raise ValueError("Invalid GROQ_API_KEY. Check your key in configs/.env")
                elif response.status_code != 200:
                    # Don't fail on other errors, just log
                    pass
            except Exception:
                # If check fails, continue anyway (might be network issue)
                pass
        elif self.provider == "huggingface":
            self.api_key = os.getenv("HUGGINGFACE_API_KEY")
            if not self.api_key:
                raise ValueError("HUGGINGFACE_API_KEY not set in configs/.env")
            self.base_url = "https://api-inference.huggingface.co"
        elif self.provider == "together":
            self.api_key = os.getenv("TOGETHER_API_KEY")
            if not self.api_key:
                raise ValueError("TOGETHER_API_KEY not set in configs/.env")
            self.base_url = "https://api.together.xyz/v1"
        elif self.provider == "gemini":
            self.api_key = os.getenv("GOOGLE_API_KEY")
            if not self.api_key:
                raise ValueError("GOOGLE_API_KEY not set in configs/.env")
            self.base_url = "https://generativelanguage.googleapis.com/v1beta"
        elif self.provider == "ollama":
            # Ollama is local, no API key needed
            self.api_key = None
            self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        else:
            raise ValueError(f"Unknown provider: {self.provider}")
    
    def _call_groq(self, prompt: str, model: str = None) -> Dict[str, Any]:
        """Call Groq API (free tier available, very fast)."""
        # Groq model names - use correct format
        model = model or self.model or "llama-3.1-8b-instant"
        
        # Common Groq model names (as of 2024)
        # If model doesn't match, try to get available models or use default
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7,
            "max_tokens": 1024
        }
        
        try:
            response = requests.post(url, json=data, headers=headers, timeout=30)
            
            # Better error handling with helpful messages
            if response.status_code == 404:
                # Try to get available models to suggest alternatives
                try:
                    models_response = requests.get(f"{self.base_url}/models", headers={"Authorization": f"Bearer {self.api_key}"}, timeout=10)
                    if models_response.status_code == 200:
                        models_data = models_response.json()
                        available = [m.get("id", "") for m in models_data.get("data", [])[:5]]
                        available_str = ", ".join(available) if available else "unknown"
                        error_msg = f"Groq model '{model}' not found (404). Available models: {available_str}. Check your model name in configs/adapters_config.json"
                    else:
                        error_msg = f"Groq model '{model}' not found (404). Try: llama-3.1-8b-instant, llama-3.1-70b-versatile, mixtral-8x7b-32768, or gemma-7b-it"
                except:
                    error_msg = f"Groq model '{model}' not found (404). Common models: llama-3.1-8b-instant, llama-3.1-70b-versatile, mixtral-8x7b-32768"
                raise ValueError(error_msg)
            
            if response.status_code == 401:
                raise ValueError("Groq API key is invalid or expired. Check your GROQ_API_KEY in configs/.env")
            
            response.raise_for_status()
            result = response.json()
            
            if "choices" not in result or len(result["choices"]) == 0:
                raise ValueError(f"Groq API returned unexpected format: {result}")
            
            return {
                "content": result["choices"][0]["message"]["content"],
                "tokens": {
                    "prompt_tokens": result.get("usage", {}).get("prompt_tokens", estimate_tokens(prompt)),
                    "completion_tokens": result.get("usage", {}).get("completion_tokens", 0),
                    "total_tokens": result.get("usage", {}).get("total_tokens", estimate_tokens(prompt))
                },
                "model": model,
                "api_request_id": result.get("id", str(uuid.uuid4()))
            }
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 401:
                raise ValueError("Groq API key is invalid. Check your GROQ_API_KEY in configs/.env")
            elif e.response.status_code == 404:
                # Already handled above, but catch here too
                raise ValueError(f"Groq model '{model}' not found. Common models: llama-3.1-8b-instant, llama-3.1-70b-versatile, mixtral-8x7b-32768")
            else:
                error_text = e.response.text[:200] if hasattr(e, 'response') and e.response else str(e)
                raise ValueError(f"Groq API error {e.response.status_code}: {error_text}")
        except ValueError:
            # Re-raise our custom ValueError messages
            raise
        except Exception as e:
            raise ValueError(f"Groq API call failed: {str(e)}")
    
    def _call_huggingface(self, prompt: str, model: str = None) -> Dict[str, Any]:
        """Call Hugging Face Inference API (free tier available)."""
        model = model or self.model or "mistralai/Mistral-7B-Instruct-v0.2"
        url = f"{self.base_url}/models/{model}"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {"inputs": prompt}
        
        response = requests.post(url, json=data, headers=headers, timeout=60)
        response.raise_for_status()
        result = response.json()
        
        # HF returns different format
        if isinstance(result, list) and len(result) > 0:
            content = result[0].get("generated_text", str(result[0]))
        else:
            content = str(result)
        
        return {
            "content": content,
            "tokens": {
                "prompt_tokens": estimate_tokens(prompt),
                "completion_tokens": estimate_tokens(content),
                "total_tokens": estimate_tokens(prompt) + estimate_tokens(content)
            },
            "model": model,
            "api_request_id": str(uuid.uuid4())
        }
    
    def _call_together(self, prompt: str, model: str = None) -> Dict[str, Any]:
        """Call Together AI API (free tier available)."""
        model = model or self.model or "meta-llama/Llama-3-8b-chat-hf"
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7
        }
        
        response = requests.post(url, json=data, headers=headers, timeout=30)
        response.raise_for_status()
        result = response.json()
        
        return {
            "content": result["choices"][0]["message"]["content"],
            "tokens": {
                "prompt_tokens": result.get("usage", {}).get("prompt_tokens", estimate_tokens(prompt)),
                "completion_tokens": result.get("usage", {}).get("completion_tokens", 0),
                "total_tokens": result.get("usage", {}).get("total_tokens", estimate_tokens(prompt))
            },
            "model": model,
            "api_request_id": result.get("id", str(uuid.uuid4()))
        }
    
    def _call_gemini(self, prompt: str, model: str = None) -> Dict[str, Any]:
        """Call Google Gemini API (free tier available)."""
        # Gemini model names - use newer model names (2024+)
        model = model or self.model or "gemini-2.0-flash"
        
        # Map old model names to new ones
        model_mapping = {
            "gemini-pro": "gemini-2.0-flash",  # Old -> new
            "gemini": "gemini-2.0-flash",
            "gemini-1.5-flash": "gemini-2.0-flash",
            "gemini-1.5-pro": "gemini-2.0-flash",
            "gemini-pro-vision": "gemini-2.0-flash",
            "gemini-2.0-flash": "gemini-2.0-flash",
            "gemini-2.5-flash": "gemini-2.5-flash",
            "gemini-2.5-pro": "gemini-2.5-pro"
        }
        model = model_mapping.get(model, model)
        
        # Try v1beta endpoint first (newer API)
        url = f"{self.base_url}/models/{model}:generateContent"
        params = {"key": self.api_key}
        data = {
            "contents": [{
                "parts": [{"text": prompt}]
            }]
        }
        
        try:
            response = requests.post(url, json=data, params=params, timeout=30)
            
            # If 404, try v1 endpoint (older API)
            if response.status_code == 404:
                # Try v1 endpoint with different model name
                url_v1 = f"https://generativelanguage.googleapis.com/v1/models/{model}:generateContent"
                response = requests.post(url_v1, json=data, params=params, timeout=30)
            
            if response.status_code == 404:
                # Try listing available models to suggest alternatives
                try:
                    models_url = f"{self.base_url}/models"
                    models_response = requests.get(models_url, params={"key": self.api_key}, timeout=10)
                    if models_response.status_code == 200:
                        models_data = models_response.json()
                        available = [m.get("name", "").split("/")[-1] for m in models_data.get("models", [])[:5]]
                        available_str = ", ".join(available) if available else "unknown"
                        error_msg = f"Gemini model '{model}' not found (404). Available models: {available_str}. Try: gemini-1.5-flash or gemini-1.5-pro"
                    else:
                        error_msg = f"Gemini model '{model}' not found (404). Try: gemini-1.5-flash or gemini-1.5-pro"
                except:
                    error_msg = f"Gemini model '{model}' not found (404). Common models: gemini-1.5-flash, gemini-1.5-pro"
                raise ValueError(error_msg)
            
            if response.status_code == 401:
                raise ValueError("Gemini API key is invalid. Check your GOOGLE_API_KEY in configs/.env")
            
            response.raise_for_status()
            result = response.json()
            
            if "candidates" not in result or len(result["candidates"]) == 0:
                raise ValueError(f"Gemini API returned unexpected format: {result}")
            
            content = result["candidates"][0]["content"]["parts"][0]["text"]
            
            # Try to get token usage if available
            usage_info = result.get("usageMetadata", {})
            prompt_tokens = usage_info.get("promptTokenCount", estimate_tokens(prompt))
            completion_tokens = usage_info.get("candidatesTokenCount", estimate_tokens(content))
            total_tokens = usage_info.get("totalTokenCount", prompt_tokens + completion_tokens)
            
            return {
                "content": content,
                "tokens": {
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                    "total_tokens": total_tokens
                },
                "model": model,
                "api_request_id": result.get("candidates", [{}])[0].get("finishReason", str(uuid.uuid4()))
            }
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 401:
                raise ValueError("Gemini API key is invalid. Check your GOOGLE_API_KEY in configs/.env")
            elif e.response.status_code == 404:
                raise ValueError(f"Gemini model '{model}' not found. Try: gemini-1.5-flash or gemini-1.5-pro")
            else:
                error_text = e.response.text[:200] if hasattr(e, 'response') and e.response else str(e)
                raise ValueError(f"Gemini API error {e.response.status_code}: {error_text}")
        except ValueError:
            raise
        except Exception as e:
            raise ValueError(f"Gemini API call failed: {str(e)}")
    
    def _call_ollama(self, prompt: str, model: str = None) -> Dict[str, Any]:
        """Call Ollama (local, completely free, requires Ollama installed)."""
        model = model or self.model or "llama3.2"
        url = f"{self.base_url}/api/generate"
        data = {
            "model": model,
            "prompt": prompt,
            "stream": False
        }
        
        response = requests.post(url, json=data, timeout=120)  # Longer timeout for local
        response.raise_for_status()
        result = response.json()
        
        return {
            "content": result.get("response", ""),
            "tokens": {
                "prompt_tokens": result.get("prompt_eval_count", estimate_tokens(prompt)),
                "completion_tokens": result.get("eval_count", 0),
                "total_tokens": result.get("prompt_eval_count", 0) + result.get("eval_count", 0)
            },
            "model": model,
            "api_request_id": str(uuid.uuid4())
        }
    
    def _call_llm_with_retry(self, prompt: str, model: str = None) -> Dict[str, Any]:
        """Call LLM with retry logic based on provider."""
        model = model or self.model
        start_time = time.time()
        
        def _make_request():
            if self.provider == "groq":
                return self._call_groq(prompt, model)
            elif self.provider == "huggingface":
                return self._call_huggingface(prompt, model)
            elif self.provider == "together":
                return self._call_together(prompt, model)
            elif self.provider == "gemini":
                return self._call_gemini(prompt, model)
            elif self.provider == "ollama":
                return self._call_ollama(prompt, model)
            else:
                raise ValueError(f"Unsupported provider: {self.provider}")
        
        try:
            result = exponential_backoff_retry(
                _make_request,
                max_retries=self.retry_policy.get("max_retries", 3),
                base_delay=self.retry_policy.get("base_delay", 1.0),
                max_delay=self.retry_policy.get("max_delay", 30.0),
                exponential_base=self.retry_policy.get("exponential_base", 2.0),
                jitter=self.retry_policy.get("jitter", True)
            )
            
            cost = estimate_cost(result["tokens"]["total_tokens"], self.provider, self.cost_rates)
            
            # Log API call
            api_call = {
                "timestamp": time.time(),
                "adapter": f"free_llm_{self.provider}",
                "api_request_id": result.get("api_request_id"),
                "model": result["model"],
                "prompt_tokens": result["tokens"]["prompt_tokens"],
                "completion_tokens": result["tokens"]["completion_tokens"],
                "total_tokens": result["tokens"]["total_tokens"],
                "estimated_cost": cost,
                "duration": time.time() - start_time
            }
            self.api_calls.append(api_call)
            
            return {
                "content": result["content"],
                "tokens": result["tokens"],
                "cost": cost,
                "model": result["model"],
                "api_request_id": result["api_request_id"]
            }
        except Exception as e:
            # Log failed call
            api_call = {
                "timestamp": time.time(),
                "adapter": f"free_llm_{self.provider}",
                "api_request_id": None,
                "model": model,
                "error": str(e),
                "duration": time.time() - start_time
            }
            self.api_calls.append(api_call)
            raise
    
    def start_agent(self, role_spec: dict) -> str:
        """Start an agent."""
        if not hasattr(self, 'agents'):
            self.agents = {}
        
        if self.mock_mode:
            agent_id = f"free_llm_agent_{len(self.agents)}"
            self.mock_agent = MockAgent()
            self.agents[agent_id] = self.mock_agent
            self.mock_agent.start()
            return agent_id
        else:
            agent_id = f"free_llm_agent_{len(self.agents)}"
            self.agents[agent_id] = {"role": role_spec, "started": True}
            return agent_id
    
    def send_message(self, agent_id: str, message: dict) -> dict:
        """Send a message to an agent."""
        if not hasattr(self, 'agents'):
            self.agents = {}
        
        if self.mock_mode:
            if agent_id not in self.agents:
                raise ValueError(f"Agent {agent_id} not found")
            return self.agents[agent_id].send(message)
        else:
            if agent_id not in self.agents:
                raise ValueError(f"Agent {agent_id} not found")
            
            prompt = json.dumps(message, indent=2)
            llm_response = self._call_llm_with_retry(prompt)
            
            try:
                parsed = json.loads(llm_response["content"])
            except:
                parsed = {
                    "response": llm_response["content"],
                    "step_log": "LLM response processed"
                }
            
            parsed["_tokens"] = llm_response["tokens"]
            parsed["_cost"] = llm_response["cost"]
            parsed["_model"] = llm_response["model"]
            
            return parsed
    
    def run_workflow(self, workflow_callable, workflow_args: tuple, max_steps: int = 50, run_id: str = None) -> dict:
        """Run a workflow using free LLM adapter."""
        import os
        if run_id is None:
            run_id = f"free_llm_{uuid.uuid4().hex[:8]}"
        
        if self.mock_mode:
            agent = MockAgent()
            agent.start()
            result = workflow_callable(agent, *workflow_args)
            
            os.makedirs("results/adapters_test/free_llm", exist_ok=True)
            output_path = f"results/adapters_test/free_llm/{run_id}.json"
            with open(output_path, "w") as f:
                json.dump(result, f, indent=2)
            
            return result
        else:
            agent_id = self.start_agent({"role": "workflow_agent"})
            agent = RealAgent(self, agent_id)
            
            try:
                result = workflow_callable(agent, *workflow_args)
                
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
                
                os.makedirs(f"results/free_llm/{self.provider}/{result.get('scenario', 'unknown')}", exist_ok=True)
                output_path = f"results/free_llm/{self.provider}/{result.get('scenario', 'unknown')}/{run_id}.json"
                with open(output_path, "w") as f:
                    json.dump(result, f, indent=2)
                
                return result
            except Exception as e:
                error_result = {
                    "id": run_id,
                    "scenario": workflow_args[0].get("id", "unknown") if workflow_args else "unknown",
                    "status": "failed",
                    "error": str(e),
                    "api_calls": self.api_calls
                }
                
                error_path = f"results/free_llm/{self.provider}/errors/{run_id}_error.json"
                os.makedirs(os.path.dirname(error_path), exist_ok=True)
                with open(error_path, "w") as f:
                    json.dump(error_result, f, indent=2)
                
                raise
    
    def collect_logs(self, run_id: str) -> dict:
        """Collect logs for a run."""
        return {"logs": [], "result": None, "api_calls": self.api_calls}

