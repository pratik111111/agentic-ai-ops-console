# Job-Ready Multi-Agent AI System

A portfolio-grade FastAPI project that demonstrates practical AI engineering skills:

- Five specialized agents working through a structured workflow.
- Provider-agnostic LLM routing for Groq, OpenAI, Anthropic, and Gemini.
- Standard API-key folder layout that works with one key or many.
- SQLite-backed structured storage for runs, agent steps, provider events, and semantic memory.
- A semantic memory layer using deterministic local embeddings so the project runs without paid services.
- A clean FastAPI backend with a browser UI.

The app is intentionally usable with no API key. In that mode it uses a deterministic local provider so reviewers can run the project immediately. Add any single supported key to enable live provider routing.

## Project Layout

```text
.
├── api_keys/
│   ├── anthropic/
│   ├── gemini/
│   ├── groq/
│   └── openai/
├── data/
├── scripts/
├── src/job_ready_ai/
│   ├── agents/
│   ├── core/
│   ├── db/
│   ├── memory/
│   ├── services/
│   └── web/
└── tests/
```

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/init_db.py
uvicorn job_ready_ai.main:app --reload --app-dir src
```

Open `http://127.0.0.1:8000`.

## API Keys

Use one of these folders:

```text
api_keys/openai/api_key.txt
api_keys/groq/api_key.txt
api_keys/anthropic/api_key.txt
api_keys/gemini/api_key.txt
```

Only one key is required. If more than one key exists, set `AI_PROVIDER` in `.env` or your environment to one of:

```text
openai
groq
anthropic
gemini
```

Environment variables also work:

```text
OPENAI_API_KEY
GROQ_API_KEY
ANTHROPIC_API_KEY
GEMINI_API_KEY
```

Live API calls are disabled by default for safe demos. Enable them with:

```text
ALLOW_LIVE_PROVIDER_CALLS=true
```

## Run Tests

The core tests avoid external web dependencies:

```powershell
python -m unittest discover -s tests
```

## Why This Project Is Job-Ready

This codebase demonstrates the practices hiring teams look for in AI engineers:

- Clear separation between agents, orchestration, provider routing, persistence, and UI.
- Typed request and response models.
- Provider adapters behind a stable interface.
- Database migrations expressed as schema files.
- Structured event storage for auditability.
- Semantic recall independent of vendor-specific embedding APIs.
- Tests around key discovery, memory ranking, and orchestration.
- Safe defaults that prevent accidental live API spending.

