from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass

from job_ready_ai.db.repository import Repository


TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9_]+")


def _normalize_token(token: str) -> str:
    if len(token) > 4 and token.endswith("s"):
        return token[:-1]
    return token


def embed_text(text: str, dimensions: int = 128) -> list[float]:
    vector = [0.0 for _ in range(dimensions)]
    tokens = [_normalize_token(token) for token in TOKEN_PATTERN.findall(text.lower())]
    if not tokens:
        return vector

    for token in tokens:
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        index = int.from_bytes(digest[:4], "big") % dimensions
        vector[index] += 1.0

    norm = math.sqrt(sum(value * value for value in vector)) or 1.0
    return [value / norm for value in vector]


def cosine_similarity(left: list[float], right: list[float]) -> float:
    return sum(a * b for a, b in zip(left, right))


@dataclass(frozen=True)
class MemoryHit:
    id: int
    score: float
    agent_name: str
    content: str
    metadata: dict


class SemanticMemory:
    def __init__(self, repository: Repository):
        self.repository = repository

    def remember(
        self,
        content: str,
        agent_name: str = "system",
        run_id: int | None = None,
        metadata: dict | None = None,
    ) -> None:
        self.repository.add_memory(
            run_id=run_id,
            agent_name=agent_name,
            content=content,
            embedding=embed_text(content),
            metadata=metadata or {},
        )

    def search(self, query: str, limit: int = 5) -> list[MemoryHit]:
        query_vector = embed_text(query)
        hits: list[MemoryHit] = []
        for row in self.repository.list_memories():
            embedding = json.loads(row["embedding"])
            score = cosine_similarity(query_vector, embedding)
            hits.append(
                MemoryHit(
                    id=int(row["id"]),
                    score=score,
                    agent_name=row["agent_name"],
                    content=row["content"],
                    metadata=json.loads(row["metadata"]),
                )
            )
        return sorted(hits, key=lambda hit: hit.score, reverse=True)[:limit]
