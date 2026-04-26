from __future__ import annotations

from job_ready_ai.agents.base import BaseAgent


class IntakeStrategistAgent(BaseAgent):
    name = "intake_strategist"
    role = "Intake Strategist"
    system_prompt = (
        "You convert ambiguous business goals into explicit outcomes, constraints, "
        "stakeholders, risks, and acceptance criteria. Be concise and concrete."
    )

