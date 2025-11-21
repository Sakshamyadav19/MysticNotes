# Redis Agent Memory Server Setup

## Issue
Port 8000 is already in use by the LearnAI API.

## Solution
Start the Redis Agent Memory Server on port 8001:

```bash
cd /Users/sakshamyadav/Development/test/studyBuddy/agent-memory-server
PORT=8001 uv run agent-memory api --no-worker
```

Or set the port in the `.env` file:
```
PORT=8001
```

Then restart the server with:
```bash
uv run agent-memory api --no-worker
```

The backend is now configured to connect to `http://localhost:8001`.
