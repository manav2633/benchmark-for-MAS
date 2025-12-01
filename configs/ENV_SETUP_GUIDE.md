# Environment Variables Setup Guide

## Quick Start

### Step 1: Create `.env` File

```bash
# Windows PowerShell
Copy-Item configs\.env.example configs\.env

# Linux/Mac
cp configs/.env.example configs/.env
```

### Step 2: Edit `configs/.env`

Open `configs/.env` in a text editor and add your API keys.

## What Keys Do You Need?

### For MOCK_MODE (Default - No API Keys Needed)

If you're just testing in mock mode, you **don't need any API keys**. Leave all values empty:

```env
OPENAI_API_KEY=
LANGGRAPH_TOKEN=
CREWAI_API_KEY=
ANTHROPIC_API_KEY=
GOOGLE_API_KEY=
```

### For REAL_MODE with LangGraph

**Required:**
- `OPENAI_API_KEY` - For OpenAI models (gpt-3.5-turbo, gpt-4, etc.)
- `LANGGRAPH_TOKEN` - If using LangGraph cloud service (optional if using OpenAI directly)

**Example:**
```env
OPENAI_API_KEY=sk-proj-abc123def456ghi789jkl012mno345pqr678stu901vwx234yz
LANGGRAPH_TOKEN=lg_token_abc123def456
```

### For REAL_MODE with CrewAI

**Required:**
- `OPENAI_API_KEY` - For OpenAI models
- `CREWAI_API_KEY` - If using CrewAI cloud service (optional if using OpenAI directly)

**Example:**
```env
OPENAI_API_KEY=sk-proj-abc123def456ghi789jkl012mno345pqr678stu901vwx234yz
CREWAI_API_KEY=crew_abc123def456ghi789
```

### For Using Claude Models

**Required:**
- `ANTHROPIC_API_KEY` - For Claude models (claude-3-opus, claude-3-sonnet, etc.)

**Example:**
```env
ANTHROPIC_API_KEY=sk-ant-api03-abc123def456ghi789jkl012mno345pqr678stu901
```

### For Using Gemini Models

**Required:**
- `GOOGLE_API_KEY` - For Gemini models

**Example:**
```env
GOOGLE_API_KEY=AIzaSyAbc123Def456Ghi789Jkl012Mno345Pqr678
```

## Complete Example `.env` File

Here's what a complete `.env` file might look like (with example format - **replace with your actual keys**):

```env
# OpenAI API Key (required for LangGraph and CrewAI with OpenAI models)
OPENAI_API_KEY=sk-proj-abc123def456ghi789jkl012mno345pqr678stu901vwx234yz

# LangGraph Token (optional - only if using LangGraph cloud)
LANGGRAPH_TOKEN=lg_token_abc123def456

# CrewAI API Key (optional - only if using CrewAI cloud)
CREWAI_API_KEY=crew_abc123def456ghi789

# Anthropic API Key (for Claude models)
ANTHROPIC_API_KEY=sk-ant-api03-abc123def456ghi789jkl012mno345pqr678stu901

# Google API Key (for Gemini models)
GOOGLE_API_KEY=AIzaSyAbc123Def456Ghi789Jkl012Mno345Pqr678
```

## Where to Get API Keys

### OpenAI API Key
1. Go to https://platform.openai.com/api-keys
2. Sign in or create an account
3. Click "Create new secret key"
4. Copy the key (starts with `sk-`)
5. **Important:** Save it immediately - you can't view it again!

### Anthropic API Key (Claude)
1. Go to https://console.anthropic.com/
2. Sign in or create an account
3. Navigate to API Keys section
4. Create a new key
5. Copy the key (starts with `sk-ant-`)

### Google API Key (Gemini)
1. Go to https://makersuite.google.com/app/apikey
2. Sign in with Google account
3. Create a new API key
4. Copy the key (starts with `AI`)

### LangGraph Token
- Check LangGraph documentation: https://langgraph.com
- Or use OpenAI directly (no LangGraph token needed)

### CrewAI API Key
- Check CrewAI documentation: https://crewai.com
- Or use OpenAI directly (no CrewAI key needed)

## Security Best Practices

1. **Never commit `.env` to git** - It's already in `.gitignore`
2. **Don't share your keys** - Treat them like passwords
3. **Use environment-specific keys** - Different keys for dev/staging/prod
4. **Rotate keys regularly** - Especially if exposed
5. **Set usage limits** - Configure spending limits in your API provider dashboard
6. **Monitor usage** - Check API usage regularly

## Verification

After setting up your `.env` file, verify it works:

```bash
# Test that environment variables are loaded
python -c "from dotenv import load_dotenv; import os; load_dotenv('configs/.env'); print('OPENAI_API_KEY:', 'SET' if os.getenv('OPENAI_API_KEY') else 'NOT SET')"
```

## Troubleshooting

### "ModuleNotFoundError: No module named 'openai'"
```bash
pip install openai
```

### "REAL_MODE requires environment variables"
- Check that `configs/.env` exists
- Verify keys are set (no quotes, no extra spaces)
- Ensure keys are on separate lines
- Check for typos in variable names

### "Invalid API Key"
- Verify the key is correct (copy-paste, no extra spaces)
- Check if key has expired or been revoked
- Ensure key has necessary permissions
- Check API provider dashboard for key status

### Keys Not Loading
- Make sure `configs/.env` is in the `configs/` directory
- Check file encoding (should be UTF-8, no BOM)
- Verify no syntax errors (no spaces around `=`)
- Try absolute path: `load_dotenv("C:/full/path/to/configs/.env")`

## Minimal Setup for Testing

If you just want to test REAL_MODE with minimal setup:

```env
# Minimum required for LangGraph with OpenAI
OPENAI_API_KEY=sk-your-actual-key-here

# Leave others empty if not using them
LANGGRAPH_TOKEN=
CREWAI_API_KEY=
ANTHROPIC_API_KEY=
GOOGLE_API_KEY=
```

Then run:
```bash
python runner/experiment_runner.py \
    --frameworks langgraph \
    --llms openai \
    --scenarios po \
    --repeats 1 \
    --mode REAL \
    --cost-cap 1.00
```

