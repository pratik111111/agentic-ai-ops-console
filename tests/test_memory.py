from __future__ import annotations

import unittest
from pathlib import Path

from job_ready_ai.db.connection import Database
from job_ready_ai.db.repository import Repository
from job_ready_ai.memory.semantic import SemanticMemory


TEST_DB = Path.cwd() / "data" / "test_memory.db"


class SemanticMemoryTest(unittest.TestCase):
    def test_search_ranks_related_memory(self) -> None:
        if TEST_DB.exists():
            TEST_DB.unlink()
        database = Database(TEST_DB)
        database.initialize()
        memory = SemanticMemory(Repository(database))

        memory.remember("Store incident triage decisions with audit logs.", "agent")
        memory.remember("Create a mobile game scoreboard.", "agent")

        hits = memory.search("audit trail for support incidents", limit=1)

        self.assertEqual(len(hits), 1)
        self.assertIn("incident", hits[0].content)


if __name__ == "__main__":
    unittest.main()
