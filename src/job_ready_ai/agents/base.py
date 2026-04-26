from __future__ import annotations

from dataclasses import dataclass

from job_ready_ai.core.provider import LLMProvider, LLMRequest


@dataclass(frozen=True)
class AgentResult:
    agent_name: str
    role: str
    input_text: str
    output_text: str


class BaseAgent:
    name = "base"
    role = "Base Agent"
    system_prompt = "You are a helpful AI engineering agent."

    def run(self, task: str, context: str, provider: LLMProvider) -> AgentResult:
        input_text = self.build_input(task, context)
        response = provider.complete(
            LLMRequest(system_prompt=self.system_prompt, user_prompt=input_text)
        )
        return AgentResult(
            agent_name=self.name,
            role=self.role,
            input_text=input_text,
            output_text=self.postprocess(response.content),
        )

    def build_input(self, task: str, context: str) -> str:
        return f"Objective:\n{task}\n\nContext from prior agents and memory:\n{context}"

    def postprocess(self, content: str) -> str:
        return content.strip()

