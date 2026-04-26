from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from job_ready_ai.agents.orchestrator import AgentOrchestrator
from job_ready_ai.core.config import get_settings
from job_ready_ai.core.keychain import Keychain
from job_ready_ai.core.provider import build_provider
from job_ready_ai.db.connection import Database
from job_ready_ai.db.repository import Repository
from job_ready_ai.memory.semantic import SemanticMemory
from job_ready_ai.schemas import MemorySearchRequest, TaskRequest
from job_ready_ai.services.task_service import TaskService


settings = get_settings()
database = Database(settings.database_path)
database.initialize()
repository = Repository(database)
memory = SemanticMemory(repository)
provider = build_provider(settings)
orchestrator = AgentOrchestrator(repository, memory, provider)
task_service = TaskService(orchestrator)

app = FastAPI(title=settings.app_name, version="0.1.0")

WEB_DIR = Path(__file__).resolve().parent / "web"
app.mount("/static", StaticFiles(directory=WEB_DIR / "static"), name="static")


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return (WEB_DIR / "templates" / "index.html").read_text(encoding="utf-8")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "app": settings.app_name}


@app.get("/api/status")
def status() -> dict:
    keychain = Keychain(settings.key_root)
    discovered = keychain.discover()
    return {
        "appName": settings.app_name,
        "activeProvider": provider.provider_name,
        "liveCallsEnabled": settings.allow_live_provider_calls,
        "providers": [
            {
                "name": name,
                "configured": bool(keys),
                "keyCount": len(keys),
                "sources": [key.source for key in keys],
            }
            for name, keys in discovered.items()
        ],
        "agents": [
            {"name": agent.name, "role": agent.role}
            for agent in orchestrator.agents
        ],
    }


@app.post("/api/runs")
def create_run(payload: TaskRequest) -> dict:
    try:
        result = task_service.run_task(payload.objective)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "runId": result.run_id,
        "finalAnswer": result.final_answer,
        "steps": [step.__dict__ for step in result.steps],
    }


@app.get("/api/runs")
def list_runs() -> dict:
    return {"runs": repository.list_runs()}


@app.get("/api/runs/{run_id}")
def get_run(run_id: int) -> dict:
    run = repository.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found.")
    return run


@app.post("/api/memory/search")
def search_memory(payload: MemorySearchRequest) -> dict:
    hits = memory.search(payload.query, payload.limit)
    return {
        "hits": [
            {
                "id": hit.id,
                "score": round(hit.score, 4),
                "agentName": hit.agent_name,
                "content": hit.content,
                "metadata": hit.metadata,
            }
            for hit in hits
        ]
    }

