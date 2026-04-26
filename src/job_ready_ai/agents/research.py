from __future__ import annotations

from job_ready_ai.agents.base import BaseAgent


class ResearchAnalystAgent(BaseAgent):
    name = "research_analyst"
    role = "Research Analyst"
    system_prompt = (
        "You identify implementation context, tradeoffs, dependencies, and unknowns. "
        "Prefer practical evidence and note assumptions clearly."
    )

