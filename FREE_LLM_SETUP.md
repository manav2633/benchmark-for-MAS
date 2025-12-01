# Free LLM Alternatives Setup Guide

Since you're getting quota exceeded errors from OpenAI, here are **free and low-cost alternatives** you can use instead!

## 🆓 Free LLM Providers

### 1. **Groq** (Recommended - Very Fast & Free Tier)

**Why Groq:**
- ✅ **Free tier available** (generous limits)
- ✅ **Extremely fast** (uses LPU inference)
- ✅ **Easy setup**
- ✅ **Good models**: Llama 3.1, Mixtral, etc.

**Setup:**
1. Get API key: https://console.groq.com/keys
2. Add to `configs/.env`:
   ```env
   GROQ_API_KEY=your_groq_key_here
   ```
3. Run:
   ```powershell
   $env:PYTHONPATH = "."
   python runner/experiment_runner.py --frameworks groq --llms groq --scenarios po --repeats 1 --mode REAL --cost-cap 0.00
   ```

### 2. **Hugging Face Inference API** (Free Tier)

**Why Hugging Face:**
- ✅ **Free tier** (limited but available)
- ✅ **Many open models**
- ✅ **No credit card required** for free tier

**Setup:**
1. Get API key: https://huggingface.co/settings/tokens
2. Add to `configs/.env`:
   ```env
   HUGGINGFACE_API_KEY=your_hf_key_here
   ```
3. Run:
   ```powershell
   $env:PYTHONPATH = "."
   python runner/experiment_runner.py --frameworks huggingface --llms huggingface --scenarios po --repeats 1 --mode REAL --cost-cap 0.00
   ```

### 3. **Together AI** (Free Tier)

**Why Together AI:**
- ✅ **Free credits** for new users
- ✅ **Many open models** (Llama, Mistral, etc.)
- ✅ **Good performance**

**Setup:**
1. Get API key: https://api.together.xyz/settings/api-keys
2. Add to `configs/.env`:
   ```env
   TOGETHER_API_KEY=your_together_key_here
   ```
3. Run:
   ```powershell
   $env:PYTHONPATH = "."
   python runner/experiment_runner.py --frameworks together --llms together --scenarios po --repeats 1 --mode REAL --cost-cap 0.00
   ```

### 4. **Google Gemini** (Free Tier)

**Why Gemini:**
- ✅ **Free tier** available
- ✅ **Good quality**
- ✅ **Generous limits**

**Setup:**
1. Get API key: https://makersuite.google.com/app/apikey
2. Add to `configs/.env`:
   ```env
   GOOGLE_API_KEY=your_google_key_here
   ```
3. Run:
   ```powershell
   $env:PYTHONPATH = "."
   python runner/experiment_runner.py --frameworks gemini --llms gemini --scenarios po --repeats 1 --mode REAL --cost-cap 0.00
   ```

### 5. **Ollama** (Completely Free - Local)

**Why Ollama:**
- ✅ **100% free** (runs locally)
- ✅ **No API keys needed**
- ✅ **Privacy** (all local)
- ⚠️ Requires installing Ollama locally

**Setup:**
1. Install Ollama: https://ollama.ai/download
2. Pull a model:
   ```bash
   ollama pull llama3.2
   ```
3. Run (no API key needed):
   ```powershell
   $env:PYTHONPATH = "."
   python runner/experiment_runner.py --frameworks ollama --llms ollama --scenarios po --repeats 1 --mode REAL --cost-cap 0.00
   ```

## Quick Start: Use Groq (Easiest)

### Step 1: Get Groq API Key

1. Go to https://console.groq.com/
2. Sign up (free)
3. Go to API Keys: https://console.groq.com/keys
4. Create a new key
5. Copy the key

### Step 2: Add to configs/.env

```env
GROQ_API_KEY=your_actual_groq_key_here
```

### Step 3: Run Experiment

```powershell
$env:PYTHONPATH = "."
python runner/experiment_runner.py --frameworks groq --llms groq --scenarios po --repeats 1 --mode REAL --cost-cap 0.00
```

**That's it!** Groq has a generous free tier and is very fast.

## Comparison Table

| Provider | Free Tier | Speed | Setup Difficulty | Best For |
|----------|-----------|-------|-------------------|----------|
| **Groq** | ✅ Yes | ⚡⚡⚡ Very Fast | 🟢 Easy | **Recommended** |
| **Hugging Face** | ✅ Yes | ⚡ Medium | 🟢 Easy | Open models |
| **Together AI** | ✅ Yes | ⚡⚡ Fast | 🟢 Easy | Many models |
| **Gemini** | ✅ Yes | ⚡⚡ Fast | 🟢 Easy | Google ecosystem |
| **Ollama** | ✅ 100% Free | ⚡ Slow (local) | 🟡 Medium | Privacy, offline |

## Example .env File with Free Providers

```env
# Free/Alternative LLM Providers
GROQ_API_KEY=your_groq_key_here
HUGGINGFACE_API_KEY=your_hf_key_here
TOGETHER_API_KEY=your_together_key_here
GOOGLE_API_KEY=your_google_key_here

# Optional: For Ollama (local, no key needed)
# OLLAMA_BASE_URL=http://localhost:11434

# Original (if you want to use when quota resets)
OPENAI_API_KEY=your_openai_key_here
```

## Running with Free Providers

### Groq Example
```powershell
$env:PYTHONPATH = "."
python runner/experiment_runner.py `
    --frameworks groq `
    --llms groq `
    --scenarios po,loan `
    --repeats 3 `
    --mode REAL `
    --cost-cap 0.00
```

### Hugging Face Example
```powershell
$env:PYTHONPATH = "."
python runner/experiment_runner.py `
    --frameworks huggingface `
    --llms huggingface `
    --scenarios po `
    --repeats 1 `
    --mode REAL `
    --cost-cap 0.00
```

### Compare Multiple Free Providers
```powershell
$env:PYTHONPATH = "."
python runner/experiment_runner.py `
    --frameworks groq,gemini,together `
    --llms groq,gemini,together `
    --scenarios po `
    --repeats 2 `
    --mode REAL `
    --cost-cap 0.00
```

## Troubleshooting

### "GROQ_API_KEY not set"
- Make sure you added it to `configs/.env`
- Check for typos (no quotes, no spaces)
- Restart your terminal

### "Rate limit exceeded" (Groq)
- Groq free tier has rate limits
- Wait a few minutes and try again
- Or use a different provider

### "Model not found" (Hugging Face)
- Some models require accepting terms
- Go to model page on Hugging Face and accept
- Or use a different model in config

### Ollama Connection Error
- Make sure Ollama is running: `ollama serve`
- Check `OLLAMA_BASE_URL` in .env (default: http://localhost:11434)
- Verify model is pulled: `ollama list`

## Cost Comparison

All free providers listed here have **$0.00 cost** in the framework:
- Groq: Free tier (generous)
- Hugging Face: Free tier (limited)
- Together AI: Free credits
- Gemini: Free tier
- Ollama: 100% free (local)

You can set `--cost-cap 0.00` and it will still work (since they're free)!

## Recommendation

**Start with Groq** - it's the easiest, fastest, and has the best free tier for testing.







