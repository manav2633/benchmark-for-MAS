"""
Utility functions for adapters: token counting, cost estimation, retry logic.
"""

import time
import random
import math
from typing import Dict, Any, Optional, Callable
import requests


def estimate_tokens(text: str) -> int:
    """
    Estimate token count from text.
    Uses approximation: tokens ≈ ceil(len(text) / 4)
    """
    if not text:
        return 0
    return math.ceil(len(str(text)) / 4)


def count_tokens(prompt: str, completion: str = "") -> Dict[str, int]:
    """
    Count tokens in prompt and completion.
    Returns dict with prompt_tokens, completion_tokens, total_tokens.
    """
    prompt_tokens = estimate_tokens(prompt)
    completion_tokens = estimate_tokens(completion)
    total_tokens = prompt_tokens + completion_tokens
    
    return {
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": total_tokens
    }


def estimate_cost(total_tokens: int, model: str, cost_rates: Dict[str, float]) -> float:
    """
    Estimate cost based on tokens and model.
    
    Args:
        total_tokens: Total number of tokens
        model: Model name (e.g., "openai_gpt-4", "gemini")
        cost_rates: Dict mapping model names to cost per token
    
    Returns:
        Estimated cost in USD
    """
    # Try exact match first
    if model in cost_rates:
        rate = cost_rates[model]
    # Try prefix match (e.g., "gpt-4" matches "openai_gpt-4")
    elif any(model.startswith(k.split("_")[-1]) for k in cost_rates.keys()):
        matching_key = next(k for k in cost_rates.keys() if model.startswith(k.split("_")[-1]))
        rate = cost_rates[matching_key]
    else:
        rate = cost_rates.get("default", 0.00002)
    
    return total_tokens * rate


def exponential_backoff_retry(
    func: Callable,
    max_retries: int = 5,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    exponential_base: float = 2.0,
    jitter: bool = True,
    retryable_errors: tuple = (429, 500, 502, 503, 504)
) -> Any:
    """
    Execute function with exponential backoff retry logic.
    
    Args:
        func: Function to execute (should raise Exception or return response)
        max_retries: Maximum number of retries
        base_delay: Base delay in seconds
        max_delay: Maximum delay in seconds
        exponential_base: Base for exponential backoff
        jitter: Whether to add random jitter
        retryable_errors: Tuple of HTTP status codes to retry on
    
    Returns:
        Result of func()
    
    Raises:
        Exception: If all retries exhausted
    """
    last_exception = None
    
    for attempt in range(max_retries + 1):
        try:
            result = func()
            return result
        except Exception as e:
            last_exception = e
            
            # Check if it's a retryable error
            status_code = None
            if hasattr(e, 'status_code'):
                status_code = e.status_code
            elif hasattr(e, 'response') and hasattr(e.response, 'status_code'):
                status_code = e.response.status_code
            elif hasattr(e, 'code'):
                status_code = e.code
            
            # Don't retry on non-retryable errors
            if status_code and status_code not in retryable_errors:
                raise
            
            # Don't retry on non-HTTP errors (unless it's a known retryable exception)
            if status_code is None:
                # Check for specific retryable exceptions (e.g., ConnectionError, Timeout)
                retryable_exceptions = (ConnectionError, TimeoutError, requests.exceptions.RequestException)
                if not isinstance(e, retryable_exceptions):
                    raise
            
            if attempt < max_retries:
                # Calculate delay
                delay = min(base_delay * (exponential_base ** attempt), max_delay)
                if jitter:
                    delay = delay * (0.5 + random.random() * 0.5)  # Add 50% jitter
                
                time.sleep(delay)
            else:
                raise
    
    if last_exception:
        raise last_exception


def mask_secret(secret: str, show_chars: int = 4) -> str:
    """Mask a secret, showing only first and last N characters."""
    if not secret or len(secret) <= show_chars * 2:
        return "***"
    return f"{secret[:show_chars]}...{secret[-show_chars:]}"

