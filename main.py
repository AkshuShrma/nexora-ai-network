import os
import hmac
import asyncio
from datetime import datetime, timezone
from typing import List
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

APP_NAME = "NEXORA AI NETWORK"
API_KEY = os.getenv("NEXORA_API_KEY", "").strip()

app = FastAPI(title=APP_NAME, version="0.1.0", description="A cloud-ready multi-agent orchestration prototype.")
app.mount("/static", StaticFiles(directory="static"), name="static")

class RunRequest(BaseModel):
    task: str = Field(min_length=3, max_length=2000)
    agents: List[str] = Field(default_factory=lambda: ["research", "coding", "creative", "analysis"])

class AgentResult(BaseModel):
    agent: str
    status: str
    output: str

class RunResponse(BaseModel):
    run_id: str
    mode: str
    task: str
    results: List[AgentResult]
    verification: str
    final_answer: str
    created_at: str

def require_auth(provided: str | None):
    if API_KEY and not (provided and hmac.compare_digest(provided, API_KEY)):
        raise HTTPException(status_code=401, detail="Invalid or missing NEXORA API key.")

# These are transparent demo workers, not live connections to ChatGPT/Gemini/Claude.
# Replace each worker with a provider adapter when API credentials are configured.
async def research_agent(task: str) -> AgentResult:
    await asyncio.sleep(0.15)
    return AgentResult(agent="Research Agent", status="demo", output=(
        f"Research brief for: {task}\n"
        "Suggested next step: identify reliable sources, compare evidence, and record unknowns. "
        "This prototype does not perform live web searches."
    ))

async def coding_agent(task: str) -> AgentResult:
    await asyncio.sleep(0.12)
    return AgentResult(agent="Coding Agent", status="demo", output=(
        f"Technical view of: {task}\n"
        "Suggested next step: define inputs, outputs, acceptance tests, and the smallest safe implementation. "
        "No code has been executed or deployed by this demo worker."
    ))

async def creative_agent(task: str) -> AgentResult:
    await asyncio.sleep(0.10)
    return AgentResult(agent="Creative Agent", status="demo", output=(
        f"Creative approach for: {task}\n"
        "Suggested next step: produce three concepts, choose one, then draft a clear user-facing version."
    ))

async def analysis_agent(task: str) -> AgentResult:
    await asyncio.sleep(0.13)
    return AgentResult(agent="Analysis Agent", status="demo", output=(
        f"Analysis of: {task}\n"
        "Consider goals, constraints, risks, dependencies, and how success will be measured."
    ))

WORKERS = {
    "research": research_agent,
    "coding": coding_agent,
    "creative": creative_agent,
    "analysis": analysis_agent,
}

async def verifier(results: List[AgentResult]) -> str:
    if not results:
        return "No agent results were returned."
    names = [r.agent for r in results]
    if len(names) != len(set(names)):
        return "Review needed: duplicate agent output detected."
    return ("Demo verification passed: each selected worker returned an output. "
            "This checks completeness only; it does not fact-check claims against external sources.")

@app.get("/", response_class=HTMLResponse)
async def home():
    with open("static/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.get("/health")
async def health():
    return {"status": "ok", "app": APP_NAME, "mode": "demo", "version": "0.1.0"}

@app.post("/api/run", response_model=RunResponse)
async def run_network(request: RunRequest, x_api_key: str | None = Header(default=None)):
    require_auth(x_api_key)
    selected = list(dict.fromkeys(request.agents))
    unknown = [name for name in selected if name not in WORKERS]
    if unknown:
        raise HTTPException(status_code=400, detail=f"Unknown agents: {', '.join(unknown)}")
    if not selected:
        raise HTTPException(status_code=400, detail="Select at least one agent.")

    results = await asyncio.gather(*(WORKERS[name](request.task) for name in selected))
    check = await verifier(results)
    summary = "\n\n".join(f"{r.agent}: {r.output}" for r in results)
    final = (
        "NEXORA coordinated the selected demo agents. Review their individual outputs below. "
        "These are template-based demonstrations, not independent live AI model responses.\n\n"
        + summary
    )
    return RunResponse(
        run_id=f"nx-{int(datetime.now(timezone.utc).timestamp())}",
        mode="demo",
        task=request.task,
        results=results,
        verification=check,
        final_answer=final,
        created_at=datetime.now(timezone.utc).isoformat()
    )
