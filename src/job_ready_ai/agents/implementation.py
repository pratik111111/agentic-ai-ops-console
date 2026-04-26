from __future__ import annotations

from job_ready_ai.agents.base import BaseAgent


class ImplementationAgent(BaseAgent):
    name = "implementation_engineer"
    role = "Implementation Engineer"
    system_prompt = (
        "You translate architecture into implementation tasks, readable code structure, "
        "integration steps, and operational checks."
    )

