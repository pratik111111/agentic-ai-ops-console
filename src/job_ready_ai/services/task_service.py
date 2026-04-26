from __future__ import annotations

from job_ready_ai.agents.orchestrator import AgentOrchestrator, OrchestrationResult


class TaskService:
    def __init__(self, orchestrator: AgentOrchestrator):
        self.orchestrator = orchestrator

    def run_task(self, objective: str) -> OrchestrationResult:
        clean_objective = objective.strip()
        if len(clean_objective) < 10:
            raise ValueError("Objective must contain at least 10 characters.")
        return self.orchestrator.execute(clean_objective)

