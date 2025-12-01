# Quick script to run experiments with free LLM providers

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Running with Free LLM Providers" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

$env:PYTHONPATH = "."

# Check which free providers are available
$available = @()

if ($env:GROQ_API_KEY) {
    $available += "groq"
    Write-Host "✓ Groq API key found" -ForegroundColor Green
}
if ($env:HUGGINGFACE_API_KEY) {
    $available += "huggingface"
    Write-Host "✓ Hugging Face API key found" -ForegroundColor Green
}
if ($env:TOGETHER_API_KEY) {
    $available += "together"
    Write-Host "✓ Together AI API key found" -ForegroundColor Green
}
if ($env:GOOGLE_API_KEY) {
    $available += "gemini"
    Write-Host "✓ Google Gemini API key found" -ForegroundColor Green
}

# Check Ollama (local)
try {
    $ollamaCheck = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -TimeoutSec 2 -ErrorAction SilentlyContinue
    if ($ollamaCheck.StatusCode -eq 200) {
        $available += "ollama"
        Write-Host "✓ Ollama is running locally" -ForegroundColor Green
    }
} catch {
    Write-Host "✗ Ollama not running (optional)" -ForegroundColor Yellow
}

if ($available.Count -eq 0) {
    Write-Host ""
    Write-Host "⚠️  No free LLM providers configured!" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Quick setup:" -ForegroundColor Cyan
    Write-Host "1. Get Groq API key: https://console.groq.com/keys" -ForegroundColor White
    Write-Host "2. Add to configs/.env: GROQ_API_KEY=your_key_here" -ForegroundColor White
    Write-Host "3. Run this script again" -ForegroundColor White
    Write-Host ""
    exit 1
}

Write-Host ""
Write-Host "Available providers: $($available -join ', ')" -ForegroundColor Cyan
Write-Host ""

# Use first available provider
$provider = $available[0]
Write-Host "Using provider: $provider" -ForegroundColor Yellow
Write-Host ""

# Run experiment
Write-Host "Running experiment..." -ForegroundColor Yellow
python runner/experiment_runner.py `
    --frameworks $provider `
    --llms $provider `
    --scenarios po `
    --repeats 1 `
    --mode REAL `
    --cost-cap 0.00

Write-Host ""
Write-Host "==========================================" -ForegroundColor Green
Write-Host "Done! Check results/ directory" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Green







