from __future__ import annotations

from dataclasses import dataclass

from job_ready_ai.agents.architect import SystemArchitectAgent
from job_ready_ai.agents.base import AgentResult, BaseAgent
from job_ready_ai.agents.implementation import ImplementationAgent
from job_ready_ai.agents.intake import IntakeStrategistAgent
from job_ready_ai.agents.qa import QualityReviewAgent
from job_ready_ai.agents.research import ResearchAnalystAgent
from job_ready_ai.core.provider import LLMProvider
from job_ready_ai.db.repository import Repository
from job_ready_ai.memory.semantic import SemanticMemory


@dataclass(frozen=True)
class OrchestrationResult:
    run_id: int
    final_answer: str
    steps: list[AgentResult]


class AgentOrchestrator:
    def __init__(self, repository: Repository, memory: SemanticMemory, provider: LLMProvider):
        self.repository = repository
        self.memory = memory
        self.provider = provider
        self.agents: list[BaseAgent] = [
            IntakeStrategistAgent(),
            ResearchAnalystAgent(),
            SystemArchitectAgent(),
            ImplementationAgent(),
            QualityReviewAgent(),
        ]

    def execute(self, objective: str) -> OrchestrationResult:
        warmup = self.provider.complete(
            request=self._provider_probe_request(objective)
        )
        run_id = self.repository.create_run(
            objective=objective,
            provider=warmup.provider,
            model=warmup.model,
        )
        self.repository.add_provider_event(
            run_id=run_id,
            provider=warmup.provider,
            model=warmup.model,
            live=warmup.live,
            event_type="provider_selected",
            detail="Provider selected for orchestrated run.",
        )

        memory_hits = self.memory.search(objective, limit=3)
        context_parts = [
            "Relevant memory:",
            *[f"- {hit.agent_name} ({hit.score:.2f}): {hit.content}" for hit in memory_hits],
        ]
        steps: list[AgentResult] = []

        for agent in self.agents:
            context = "\n\n".join(context_parts + [step.output_text for step in steps])
            result = agent.run(objective, context, self.provider)
            steps.append(result)
            self.repository.add_agent_step(
                run_id=run_id,
                agent_name=result.agent_name,
                role=result.role,
                input_text=result.input_text,
                output_text=result.output_text,
            )
            self.memory.remember(
                content=result.output_text,
                agent_name=result.agent_name,
                run_id=run_id,
                metadata={"role": result.role, "objective": objective},
            )

        final_answer = self._compose_final_answer(objective, steps)
        self.repository.finish_run(run_id, final_answer)
        return OrchestrationResult(run_id=run_id, final_answer=final_answer, steps=steps)

    def _compose_final_answer(self, objective: str, steps: list[AgentResult]) -> str:
        sections = [f"# Delivery Plan\n\nObjective: {objective}"]
        for step in steps:
            sections.append(f"## {step.role}\n\n{step.output_text}")
        return "\n\n".join(sections)

    def _provider_probe_request(self, objective: str):
        from job_ready_ai.core.provider import LLMRequest

        return LLMRequest(
            system_prompt="Return a short acknowledgement for provider selection.",
            user_prompt=f"Prepare to orchestrate this objective: {objective}",
            temperature=0.0,
        )

