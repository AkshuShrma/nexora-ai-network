# NEXORA AI NETWORK — Prototype v0.1

A cloud-ready multi-agent orchestration demo with a mobile-friendly web UI.

## Important: what works now
- Mobile-friendly dashboard
- Task submission API
- Parallel execution of four specialist demo workers
- Result aggregation and a basic completeness check
- Docker deployment support
- Optional API-key protection for `/api/run`

## What is NOT connected yet
The four workers are transparent template-based demo workers. They are **not** live connections to ChatGPT, Gemini, Claude, or other AI services. The verifier checks that outputs arrived; it does not independently fact-check them.

## Run locally
Requires Python 3.10+.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Open http://127.0.0.1:8000

## Deploy with Docker
```bash
docker build -t nexora-ai-network .
docker run -p 8000:8000 -e NEXORA_API_KEY="your-long-random-secret" nexora-ai-network
```
Open the public URL provided by your chosen cloud host after deploying the container.

## API
`GET /health`

`POST /api/run`
```json
{
  "task": "Plan a small website launch",
  "agents": ["research", "coding", "creative", "analysis"]
}
```
If `NEXORA_API_KEY` is set, send it as the `X-API-Key` request header.

## Production roadmap
1. Add provider adapters for model APIs; keep credentials in cloud secret storage, never in browser code.
2. Add user accounts, rate limits, usage budgets, and audit logs.
3. Add PostgreSQL for users, tasks, agent runs, and results.
4. Add a real verification stage with source references and explicit uncertainty.
5. Add human approval before agents can send messages, publish content, spend money, or modify external systems.
6. Add tenant isolation and monitoring before offering this as a public business.

## Architecture
Browser UI -> FastAPI orchestrator -> specialist workers -> verifier/aggregator -> response.
The current workers run concurrently with `asyncio.gather`. Provider adapters can later replace each worker without changing the UI contract.


## Optional real-model integration path (no paid API key)
- `providers.py` contains an Ollama-compatible adapter.
- Ollama must run on a reachable machine/server; a managed web host generally cannot assume a local Ollama process exists.
- Configure `OLLAMA_URL` and `OLLAMA_MODEL` as server-side environment variables.
- Before wiring this into public requests, add authentication, request limits, timeouts, output-size limits, and usage monitoring.
- A model described as free may still require compute, hosting, bandwidth, and may have provider-specific terms.
- Do not put provider secrets in frontend JavaScript or commit `.env` files.
