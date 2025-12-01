# Quick Fix: Quota Exceeded - Use Free LLM Alternatives

## 🚀 Fastest Solution: Use Groq (Recommended)

### Step 1: Get Groq API Key (2 minutes)

1. Go to: https://console.groq.com/
2. Sign up (free, no credit card needed)
3. Go to API Keys: https://console.groq.com/keys
4. Click "Create API Key"
5. Copy the key

### Step 2: Add to configs/.env

Open `configs/.env` and add:

```env
GROQ_API_KEY=your_groq_key_here
```

**Important:** Replace `your_groq_key_here` with your actual key (no quotes, no spaces).

### Step 3: Run with Groq

```powershell
$env:PYTHONPATH = "."
python runner/experiment_runner.py --frameworks groq --llms groq --scenarios po --repeats 1 --mode REAL --cost-cap 0.00
```

**That's it!** Groq is free, fast, and works exactly like OpenAI.

## Other Free Options

### Option 2: Google Gemini (Free Tier)

1. Get key: https://makersuite.google.com/app/apikey
2. Add to `configs/.env`:
   ```env
   GOOGLE_API_KEY=your_google_key_here
   ```
3. Run:
   ```powershell
   $env:PYTHONPATH = "."
   python runner/experiment_runner.py --frameworks gemini --llms gemini --scenarios po --repeats 1 --mode REAL --cost-cap 0.00
   ```

### Option 3: Hugging Face (Free Tier)

1. Get key: https://huggingface.co/settings/tokens
2. Add to `configs/.env`:
   ```env
   HUGGINGFACE_API_KEY=your_hf_key_here
   ```
3. Run:
   ```powershell
   $env:PYTHONPATH = "."
   python runner/experiment_runner.py --frameworks huggingface --llms huggingface --scenarios po --repeats 1 --mode REAL --cost-cap 0.00
   ```

### Option 4: Together AI (Free Credits)

1. Get key: https://api.together.xyz/settings/api-keys
2. Add to `configs/.env`:
   ```env
   TOGETHER_API_KEY=your_together_key_here
   ```
3. Run:
   ```powershell
   $env:PYTHONPATH = "."
   python runner/experiment_runner.py --frameworks together --llms together --scenarios po --repeats 1 --mode REAL --cost-cap 0.00
   ```

## Quick Test Script

Use the provided script to automatically detect and use available free providers:

```powershell
.\scripts\run_with_free_llm.ps1
```

This will:
- Check which free providers you have configured
- Use the first available one
- Run a test experiment

## Why These Are Better Right Now

✅ **No quota issues** - Fresh free tiers  
✅ **$0.00 cost** - Completely free  
✅ **Same interface** - Works with your existing code  
✅ **Fast setup** - Just add API key to .env  

## Your Updated .env File

Your `configs/.env` should look like this:

```env
# Free alternatives (use these!)
GROQ_API_KEY=your_groq_key_here
GOOGLE_API_KEY=your_google_key_here
HUGGINGFACE_API_KEY=your_hf_key_here
TOGETHER_API_KEY=your_together_key_here

# Original (keep for when quota resets)
OPENAI_API_KEY=your_openai_key_here
```

## Comparison

| Provider | Free Tier | Speed | Setup Time |
|----------|-----------|-------|------------|
| **Groq** ⭐ | ✅ Generous | ⚡⚡⚡ Very Fast | 2 min |
| Gemini | ✅ Good | ⚡⚡ Fast | 2 min |
| Hugging Face | ✅ Limited | ⚡ Medium | 2 min |
| Together AI | ✅ Credits | ⚡⚡ Fast | 2 min |

## Recommendation

**Start with Groq** - it's the easiest and fastest to set up, with the best free tier.

See `FREE_LLM_SETUP.md` for detailed instructions on all providers.







