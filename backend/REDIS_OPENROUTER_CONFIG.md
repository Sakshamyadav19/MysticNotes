# Configure Redis Agent Memory Server with OpenRouter

## Environment Variables

Add these to your `agent-memory-server/.env` file:

```bash
# OpenRouter Configuration
OPENAI_API_KEY=your_openrouter_api_key_here
OPENAI_BASE_URL=https://openrouter.ai/api/v1

# Optional: Specify models
GENERATION_MODEL=openai/gpt-4o
EMBEDDING_MODEL=openai/text-embedding-3-small
```

## Important Notes

1. **API Key**: Use your OpenRouter API key (starts with `sk-or-...`)
2. **Base URL**: Set to `https://openrouter.ai/api/v1` to route through OpenRouter
3. **Model Names**: Prefix with `openai/` for OpenRouter routing
4. **Embeddings**: OpenRouter supports OpenAI embedding models

## Restart the Server

After updating `.env`:
```bash
# Stop the current server (Ctrl+C)
# Then restart:
PORT=8001 uv run agent-memory api --no-worker
```

## Verify Configuration

The server logs should show:
```
Available OpenAI models: ...
generation_model: openai/gpt-4o
embedding_model: openai/text-embedding-3-small
```
