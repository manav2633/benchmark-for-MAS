"""
Adapter registry for multi-agent frameworks.
"""

from adapters.mock_agent import MockAgent
from adapters.langgraph_adapter import LangGraphAdapter
from adapters.crewai_adapter import CrewAAdapter as CrewAIAdapter
from adapters.free_llm_adapter import FreeLLMAdapter

ADAPTER_REGISTRY = {
    "mock": MockAgent,
    "langgraph": LangGraphAdapter,
    "crewai": CrewAIAdapter,
    "free_llm": FreeLLMAdapter,
    "groq": FreeLLMAdapter,  # Alias
    "huggingface": FreeLLMAdapter,  # Alias
    "together": FreeLLMAdapter,  # Alias
    "gemini": FreeLLMAdapter,  # Alias
    "ollama": FreeLLMAdapter,  # Alias
}

def get_adapter(name: str, config: dict = None, mock_mode: bool = True):
    """Get an adapter instance by name."""
    if name not in ADAPTER_REGISTRY:
        raise ValueError(f"Unknown adapter: {name}. Available: {list(ADAPTER_REGISTRY.keys())}")
    
    adapter_class = ADAPTER_REGISTRY[name]
    if name == "mock":
        return adapter_class()
    
    # For free LLM adapters, set provider from name
    if name in ["groq", "huggingface", "together", "gemini", "ollama"]:
        config = config or {}
        config["provider"] = name
        config["mock_mode"] = mock_mode
    
    return adapter_class(config or {}, mock_mode=mock_mode)

