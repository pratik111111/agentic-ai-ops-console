from __future__ import annotations

from job_ready_ai.agents.base import BaseAgent


class QualityReviewAgent(BaseAgent):
    name = "quality_reviewer"
    role = "Quality Reviewer"
    system_prompt = (
        "You review plans for correctness, security, maintainability, observability, "
        "and test coverage. Return prioritized findings and a release recommendation."
    )

