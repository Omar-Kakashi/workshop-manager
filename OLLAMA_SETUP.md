# 🎉 FREE AI Setup with Ollama

Your Workshop Manager is now configured to use **Ollama** - a completely FREE local AI that runs on your computer!

## Quick Setup (5 minutes)

### Step 1: Install Ollama

**Windows:**
1. Download from: https://ollama.ai/download/windows
2. Run the installer
3. Ollama will start automatically

**macOS:**
```bash
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

### Step 2: Download an AI Model (FREE)

Open a new terminal and run:

```bash
# Recommended: Llama 3.2 (4.7GB) - Fast and good quality
ollama pull llama3.2

# OR Alternative models:
# ollama pull llama3.2:1b    # Smallest (1.3GB) - Fastest
# ollama pull mistral        # (4.1GB) - Good balance
# ollama pull phi3           # (2.2GB) - Microsoft's model
```

### Step 3: Start Ollama Server

```bash
ollama serve
```

**That's it!** Your Workshop Manager AI is now ready to use - 100% FREE! 🎊

---

## Testing the AI

1. Start your Django backend:
```bash
cd backend
python manage.py runserver
```

2. Go to your frontend AI Chat at: `http://localhost:3000/ai/assistant`

3. Ask questions like:
   - "What's the current workshop capacity?"
   - "Which technician is underutilized today?"
   - "Show me overdue jobs"

---

## Switching Between AI Providers

Edit your `.env` file:

### Use Ollama (FREE - Default):
```env
AI_PROVIDER=ollama
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

### Use OpenAI (Paid - Better Quality):
```env
AI_PROVIDER=openai
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o-mini
```

### Use Claude (Paid - Best Reasoning):
```env
AI_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-your-key-here
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022
```

---

## Available Ollama Models

| Model | Size | Speed | Quality | Best For |
|-------|------|-------|---------|----------|
| **llama3.2** ⭐ | 4.7GB | Fast | Very Good | Recommended default |
| llama3.2:1b | 1.3GB | Very Fast | Good | Low-end PCs |
| mistral | 4.1GB | Fast | Very Good | Alternative to llama |
| phi3 | 2.2GB | Very Fast | Good | Microsoft lovers |
| codellama | 3.8GB | Fast | Good | Code-heavy queries |

---

## Troubleshooting

**"Ollama is not running"** error:
- Make sure `ollama serve` is running in a terminal
- Check Ollama is accessible: `curl http://localhost:11434`

**Model not found:**
- Pull the model first: `ollama pull llama3.2`
- List available models: `ollama list`

**Slow responses:**
- Use a smaller model: `ollama pull llama3.2:1b`
- Upgrade to paid API (OpenAI/Claude) for cloud speed

**Want better quality:**
- Try `ollama pull llama3.1:70b` (needs 40GB RAM!)
- Or switch to OpenAI GPT-4o-mini ($10/month)

---

## Cost Comparison

| Provider | Monthly Cost | Quality | Speed |
|----------|--------------|---------|-------|
| **Ollama** | **$0 (FREE)** | Very Good | Medium |
| OpenAI GPT-4o-mini | ~$10-20 | Excellent | Very Fast |
| Claude 3.5 Sonnet | ~$30-50 | Excellent | Fast |

**Recommendation:** Start with Ollama (FREE), upgrade to OpenAI later if needed.

---

## Next Steps

1. Install Ollama: https://ollama.ai
2. Run: `ollama pull llama3.2`
3. Run: `ollama serve`
4. Open your Workshop Manager frontend
5. Go to `/ai/assistant` and start chatting!

Enjoy your FREE AI-powered workshop assistant! 🚀
