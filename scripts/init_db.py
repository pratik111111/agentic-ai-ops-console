from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from job_ready_ai.core.config import get_settings
from job_ready_ai.db.connection import Database


def main() -> None:
    settings = get_settings()
    database = Database(settings.database_path)
    database.initialize()
    print(f"Database initialized at {settings.database_path}")


if __name__ == "__main__":
    main()

