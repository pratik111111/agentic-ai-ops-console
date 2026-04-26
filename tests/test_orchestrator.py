from __future__ import annotations

import unittest
from pathlib import Path

from job_ready_ai.agents.orchestrator import AgentOrchestrator
from job_ready_ai.core.provider import LocalSimulationProvider
from job_ready_ai.db.connection import Database
from job_ready_ai.db.repository import Repository
from job_ready_ai.memory.semantic import SemanticMemory


TEST_DB = Path.cwd() / "data" / "test_orchestrator.db"


class OrchestratorTest(unittest.TestCase):
    def test_runs_five_specialized_agents(self) -> None:
        if TEST_DB.exists():
            TEST_DB.unlink()
        database = Database(TEST_DB)
        database.initialize()
        repository = Repository(database)
        memory = SemanticMemory(repository)
        orchestrator = AgentOrchestrator(repository, memory, LocalSimulationProvider())

        result = orchestrator.execute(
            "Design an AI engineering portfolio project with providers and memory."
        )

        self.assertEqual(len(result.steps), 5)
        self.assertIn("Quality Reviewer", result.final_answer)
        self.assertEqual(repository.get_run(result.run_id)["status"], "completed")


if __name__ == "__main__":
    unittest.main()
