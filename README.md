# Google ADK Multi-Agent Pipeline + PostgreSQL Session Storage

Demonstrates persistent multi-agent session and state storage in **Google Agent Development Kit (ADK)** using **`DatabaseSessionService`** backed by **PostgreSQL 17**.

## What Is Included
- **`docker-compose.yml`**: Local PostgreSQL 17 instance (`adk_sessions` DB).
- **`run_persistent.py`**: Production `Runner` + `DatabaseSessionService` lifecycle script showing session creation, resumption across restarts, and persisted state inspection.
- **`research_pipeline/`**: `SequentialAgent` + `ParallelAgent` + `LoopAgent` pipeline utilizing both session-scoped state (`market_notes`, `current_draft`) and cross-session user-scoped state (`user:preferred_stack`).

## Quickstart

### 1. Start PostgreSQL
```bash
docker compose up -d
```

### 2. Install Dependencies & Configure `.env`
```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# Set GOOGLE_API_KEY in .env
```

### 3. Run the Persistent Runner Script
```bash
python run_persistent.py
```
Run `python run_persistent.py` a second time to verify that ADK loads the existing session and event history directly from PostgreSQL.

### 4. Or Run `adk web` Backed by PostgreSQL
```bash
adk web --session_service_uri="postgresql+asyncpg://adk_user:adk_password@localhost:5432/adk_sessions" --port 8000
```
