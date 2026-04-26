from __future__ import annotations

import json
from typing import Any

from job_ready_ai.db.connection import Database


class Repository:
    def __init__(self, database: Database):
        self.database = database

    def create_run(self, objective: str, provider: str, model: str) -> int:
        with self.database.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO runs (objective, provider, model, status)
                VALUES (?, ?, ?, ?)
                """,
                (objective, provider, model, "running"),
            )
            return int(cursor.lastrowid)

    def finish_run(self, run_id: int, final_answer: str, status: str = "completed") -> None:
        with self.database.connect() as connection:
            connection.execute(
                "UPDATE runs SET status = ?, final_answer = ? WHERE id = ?",
                (status, final_answer, run_id),
            )

    def add_agent_step(
        self,
        run_id: int,
        agent_name: str,
        role: str,
        input_text: str,
        output_text: str,
    ) -> None:
        with self.database.connect() as connection:
            connection.execute(
                """
                INSERT INTO agent_steps (run_id, agent_name, role, input_text, output_text)
                VALUES (?, ?, ?, ?, ?)
                """,
                (run_id, agent_name, role, input_text, output_text),
            )

    def add_memory(
        self,
        run_id: int | None,
        agent_name: str,
        content: str,
        embedding: list[float],
        metadata: dict[str, Any] | None = None,
    ) -> None:
        with self.database.connect() as connection:
            connection.execute(
                """
                INSERT INTO memories (run_id, agent_name, content, embedding, metadata)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    agent_name,
                    content,
                    json.dumps(embedding),
                    json.dumps(metadata or {}),
                ),
            )

    def list_memories(self) -> list[dict[str, Any]]:
        with self.database.connect() as connection:
            rows = connection.execute(
                "SELECT id, run_id, agent_name, content, embedding, metadata, created_at FROM memories"
            ).fetchall()
        return [dict(row) for row in rows]

    def add_provider_event(
        self,
        run_id: int | None,
        provider: str,
        model: str,
        live: bool,
        event_type: str,
        detail: str,
    ) -> None:
        with self.database.connect() as connection:
            connection.execute(
                """
                INSERT INTO provider_events (run_id, provider, model, live, event_type, detail)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (run_id, provider, model, int(live), event_type, detail),
            )

    def list_runs(self) -> list[dict[str, Any]]:
        with self.database.connect() as connection:
            rows = connection.execute(
                """
                SELECT id, objective, provider, model, status, final_answer, created_at
                FROM runs
                ORDER BY id DESC
                LIMIT 25
                """
            ).fetchall()
        return [dict(row) for row in rows]

    def get_run(self, run_id: int) -> dict[str, Any] | None:
        with self.database.connect() as connection:
            run = connection.execute(
                """
                SELECT id, objective, provider, model, status, final_answer, created_at
                FROM runs
                WHERE id = ?
                """,
                (run_id,),
            ).fetchone()
            if not run:
                return None
            steps = connection.execute(
                """
                SELECT agent_name, role, input_text, output_text, created_at
                FROM agent_steps
                WHERE run_id = ?
                ORDER BY id ASC
                """,
                (run_id,),
            ).fetchall()
        payload = dict(run)
        payload["steps"] = [dict(step) for step in steps]
        return payload

