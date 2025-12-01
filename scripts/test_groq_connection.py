"""
Test script to verify Groq API connection and list available models.
"""

import os
import sys
import requests
from dotenv import load_dotenv

load_dotenv("configs/.env")

def test_groq_connection():
    """Test Groq API connection and list available models."""
    api_key = os.getenv("GROQ_API_KEY")
    
    if not api_key:
        print("❌ ERROR: GROQ_API_KEY not set in configs/.env")
        print("\nTo fix:")
        print("1. Get API key from: https://console.groq.com/keys")
        print("2. Add to configs/.env: GROQ_API_KEY=your_key_here")
        return False
    
    print(f"✓ GROQ_API_KEY found: {api_key[:8]}...{api_key[-4:]}")
    print("\nTesting Groq API connection...")
    
    base_url = "https://api.groq.com/openai/v1"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    # Test 1: List available models
    print("\n1. Listing available models...")
    try:
        response = requests.get(f"{base_url}/models", headers=headers, timeout=10)
        
        if response.status_code == 401:
            print("❌ ERROR: Invalid API key")
            print("   Check that your GROQ_API_KEY in configs/.env is correct")
            return False
        elif response.status_code == 200:
            models_data = response.json()
            models = [m.get("id", "") for m in models_data.get("data", [])]
            print(f"✓ Found {len(models)} available models:")
            for model in models[:10]:  # Show first 10
                print(f"   - {model}")
            if len(models) > 10:
                print(f"   ... and {len(models) - 10} more")
        else:
            print(f"⚠️  Unexpected status code: {response.status_code}")
            print(f"   Response: {response.text[:200]}")
    except Exception as e:
        print(f"❌ Error listing models: {e}")
        return False
    
    # Test 2: Try a simple chat completion
    print("\n2. Testing chat completion...")
    test_model = "llama-3.1-8b-instant"  # Common Groq model
    test_data = {
        "model": test_model,
        "messages": [{"role": "user", "content": "Say hello"}],
        "max_tokens": 10
    }
    
    try:
        response = requests.post(
            f"{base_url}/chat/completions",
            json=test_data,
            headers=headers,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            content = result["choices"][0]["message"]["content"]
            print(f"✓ Chat completion successful!")
            print(f"   Model: {test_model}")
            print(f"   Response: {content[:100]}...")
            return True
        elif response.status_code == 404:
            print(f"❌ Model '{test_model}' not found (404)")
            print(f"   Response: {response.text[:200]}")
            print(f"\n   Try using one of the models listed above")
            return False
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"   Response: {response.text[:200]}")
            return False
    except Exception as e:
        print(f"❌ Error testing chat completion: {e}")
        return False

if __name__ == "__main__":
    success = test_groq_connection()
    if success:
        print("\n✅ Groq API connection test passed!")
        print("\nYou can now run experiments with:")
        print("  python runner/experiment_runner.py --frameworks groq --llms groq --scenarios po --repeats 1 --mode REAL --cost-cap 0.00")
    else:
        print("\n❌ Groq API connection test failed")
        print("   Please fix the issues above and try again")
        sys.exit(1)







