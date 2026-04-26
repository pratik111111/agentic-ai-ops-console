from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _find_project_root() -> Path:
    current = Path(__file__).resolve()
    for parent in current.parents:
        if (parent / "api_keys").exists() or (parent / "pyproject.toml").exists():
            return parent
    return current.parents[3]


def _load_dotenv(root: Path) -> None:
    env_path = root / ".env"
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


@dataclass(frozen=True)
class Settings:
    app_name: str
    project_root: Path
    database_path: Path
    key_root: Path
    ai_provider: str | None
    allow_live_provider_calls: bool
    models: dict[str, str]


def get_settings() -> Settings:
    root = _find_project_root()
    _load_dotenv(root)

    database_url = os.getenv("DATABASE_URL", "sqlite:///data/app.db")
    if not database_url.startswith("sqlite:///"):
        raise ValueError("Only sqlite:/// database URLs are supported in this demo.")

    relative_db_path = database_url.replace("sqlite:///", "", 1)
    database_path = Path(relative_db_path)
    if not database_path.is_absolute():
        database_path = root / database_path

    provider = os.getenv("AI_PROVIDER", "").strip().lower() or None
    allow_live = os.getenv("ALLOW_LIVE_PROVIDER_CALLS", "false").lower() in {"1", "true", "yes"}

    return Settings(
        app_name=os.getenv("APP_NAME", "Job-Ready Multi-Agent AI System"),
        project_root=root,
        database_path=database_path,
        key_root=root / "api_keys",
        ai_provider=provider,
        allow_live_provider_calls=allow_live,
        models={
            "openai": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            "groq": os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            "anthropic": os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-latest"),
            "gemini": os.getenv("GEMINI_MODEL", "gemini-1.5-pro"),
        },
    )

