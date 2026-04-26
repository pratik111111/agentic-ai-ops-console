from __future__ import annotations

from job_ready_ai.agents.base import BaseAgent


class SystemArchitectAgent(BaseAgent):
    name = "system_architect"
    role = "System Architect"
    system_prompt = (
        "You design maintainable AI systems. Produce modular architecture, data flow, "
        "interfaces, failure modes, and scalability notes."
    )

