"""
Test script to verify Gemini API connection and list available models.
"""

import os
import sys
import requests
from dotenv import load_dotenv

load_dotenv("configs/.env")

def test_gemini_connection():
    """Test Gemini API connection and list available models."""
    api_key = os.getenv("GOOGLE_API_KEY")
    
    if not api_key:
        print("❌ ERROR: GOOGLE_API_KEY not set in configs/.env")
        print("\nTo fix:")
        print("1. Get API key from: https://makersuite.google.com/app/apikey")
        print("2. Add to configs/.env: GOOGLE_API_KEY=your_key_here")
        return False
    
    print(f"✓ GOOGLE_API_KEY found: {api_key[:8]}...{api_key[-4:]}")
    print("\nTesting Gemini API connection...")
    
    base_url = "https://generativelanguage.googleapis.com/v1beta"
    params = {"key": api_key}
    
    # Test 1: List available models
    print("\n1. Listing available models...")
    try:
        response = requests.get(f"{base_url}/models", params=params, timeout=10)
        
        if response.status_code == 401:
            print("❌ ERROR: Invalid API key")
            print("   Check that your GOOGLE_API_KEY in configs/.env is correct")
            return False
        elif response.status_code == 200:
            models_data = response.json()
            models = [m.get("name", "").replace("models/", "") for m in models_data.get("models", [])]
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
    
    # Test 2: Try a simple generateContent
    print("\n2. Testing generateContent...")
    # Try newer models first (2024+)
    test_models = ["gemini-2.0-flash", "gemini-2.5-flash", "gemini-2.5-pro", "gemini-1.5-flash", "gemini-pro"]
    
    for test_model in test_models:
        print(f"   Trying model: {test_model}...")
        url = f"{base_url}/models/{test_model}:generateContent"
        test_data = {
            "contents": [{
                "parts": [{"text": "Say hello"}]
            }]
        }
        
        try:
            response = requests.post(url, json=test_data, params=params, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                content = result["candidates"][0]["content"]["parts"][0]["text"]
                print(f"✓ Chat completion successful with {test_model}!")
                print(f"   Response: {content[:100]}...")
                print(f"\n✅ Recommended model: {test_model}")
                return True
            elif response.status_code == 404:
                print(f"   ✗ Model '{test_model}' not found (404)")
            else:
                print(f"   ✗ Error {response.status_code}: {response.text[:100]}")
        except Exception as e:
            print(f"   ✗ Error: {e}")
    
    print("\n❌ None of the test models worked")
    print("   Check the available models listed above and use one of those")
    return False

if __name__ == "__main__":
    success = test_gemini_connection()
    if success:
        print("\n✅ Gemini API connection test passed!")
        print("\nYou can now run experiments with:")
        print("  python runner/experiment_runner.py --frameworks gemini --llms gemini --scenarios po --repeats 1 --mode REAL --cost-cap 0.00")
    else:
        print("\n❌ Gemini API connection test failed")
        print("   Please fix the issues above and try again")
        sys.exit(1)

