from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from job_ready_ai.agents.orchestrator import AgentOrchestrator
from job_ready_ai.core.config import get_settings
from job_ready_ai.core.provider import build_provider
from job_ready_ai.db.connection import Database
from job_ready_ai.db.repository import Repository
from job_ready_ai.memory.semantic import SemanticMemory
from job_ready_ai.services.task_service import TaskService


def main() -> None:
    settings = get_settings()
    database = Database(settings.database_path)
    database.initialize()
    repository = Repository(database)
    memory = SemanticMemory(repository)
    provider = build_provider(settings)
    service = TaskService(AgentOrchestrator(repository, memory, provider))
    result = service.run_task(
        "Design a production-ready AI support triage system with memory, audit logs, "
        "provider flexibility, and a release checklist."
    )
    print(result.final_answer)


if __name__ == "__main__":
    main()

