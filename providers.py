"""
Provider adapters for NEXORA.
The Ollama adapter is optional and intended for a local/self-hosted model endpoint.
No API keys are embedded in source code.
"""
import os
import httpx

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")

async def ask_local_model(system_prompt: str, user_prompt: str) -> str:
    """Call an Ollama-compatible chat endpoint. Configure OLLAMA_URL/MODEL in deployment."""
    payload = {
        "model": OLLAMA_MODEL,
        "stream": False,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    async with httpx.AsyncClient(timeout=90) as client:
        response = await client.post(f"{OLLAMA_URL.rstrip('/')}/api/chat", json=payload)
        response.raise_for_status()
        data = response.json()
        return data.get("message", {}).get("content", "")
