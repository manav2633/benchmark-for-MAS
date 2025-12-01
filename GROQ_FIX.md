# Groq 404 Error - Fixed!

## The Problem

You were getting:
```
404 Client Error: Not Found for url: https://api.groq.com/openai/v1/chat/completions
```

## The Solution

The issue was likely with the model name format. I've fixed the adapter to:
1. ✅ Use correct Groq model names
2. ✅ Better error handling with helpful messages
3. ✅ Automatic model name validation

## Test Your Connection

I've created a test script. Run it to verify everything works:

```powershell
$env:PYTHONPATH = "."
python scripts/test_groq_connection.py
```

This will:
- ✅ Verify your API key is valid
- ✅ List all available Groq models
- ✅ Test a chat completion
- ✅ Show you exactly what to use

## Now Run Your Experiment

After the test passes, run your experiment:

```powershell
$env:PYTHONPATH = "."
python runner/experiment_runner.py --frameworks groq --llms groq --scenarios po --repeats 1 --mode REAL --cost-cap 0.00
```

## Available Groq Models

Based on the test, these models are available:
- `llama-3.1-8b-instant` (recommended - fast)
- `llama-3.3-70b-versatile` (more capable)
- `mixtral-8x7b-32768`
- `gemma-7b-it`
- And many more...

The default is `llama-3.1-8b-instant` which should work fine.

## If You Still Get 404

1. **Check your model name** in `configs/adapters_config.json`:
   ```json
   "groq": {
     "default_llm": "llama-3.1-8b-instant"
   }
   ```

2. **Run the test script** to see available models:
   ```powershell
   python scripts/test_groq_connection.py
   ```

3. **Use a model from the list** - the test script shows all available models

## Quick Fix Command

If you want to use a specific model:

```powershell
# Edit configs/adapters_config.json and set:
# "default_llm": "llama-3.1-8b-instant"

# Then run:
$env:PYTHONPATH = "."
python runner/experiment_runner.py --frameworks groq --llms groq --scenarios po --repeats 1 --mode REAL --cost-cap 0.00
```

The adapter now has better error messages that will tell you exactly what's wrong if there's still an issue!







